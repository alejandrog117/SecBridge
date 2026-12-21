#!/usr/bin/env bash

set -euo pipefail

# Load shared integration testing functions
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

trap cleanup EXIT

info "SecBridge Multi-Source Routing Integration Test"

check_dependencies
prepare_environment

cd "$PROJECT_ROOT"

PYTHONPATH="$PROJECT_ROOT/src" timeout 90s "$PYTHON" -u - "$TEST_DIR" <<'PY'
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import yaml
import secbridge
from inputs.log_reader import LogReader


# Prepare isolated test directories
root = Path(sys.argv[1])

zeek = root / "zeek"
zeek.mkdir()

eve = root / "eve.json"
system = root / "syslog.log"
storage = root / "normalized.jsonl"

now = datetime.now(timezone.utc)
stamp = now.isoformat(timespec="microseconds")

src = "192.0.2.10"
dst = "198.51.100.20"


# Generate synthetic Suricata events
def sur(kind, uid, **extra):
    dns = kind == "dns"

    return json.dumps(
        dict(
            timestamp=stamp,
            event_type=kind,
            flow_id=uid,
            src_ip=src,
            dest_ip=dst,
            src_port=50001,
            dest_port=53 if dns else 443,
            proto="UDP" if dns else "TCP",
            **extra
        )
    )


# Generate synthetic Zeek events
def zlog(uid, port, **extra):
    return json.dumps({
        "ts": now.timestamp(),
        "uid": uid,
        "id.orig_h": src,
        "id.resp_h": dst,
        "id.orig_p": 50002,
        "id.resp_p": port,
        "proto": "udp" if port == 53 else "tcp",
        **extra
    })


# Define synthetic input events
samples = {
    eve: [
        sur(
            "alert",
            101,
            alert={
                "signature_id": 100001,
                "severity": 2,
                "signature": "Test alert",
                "category": "Test"
            }
        ),
        sur(
            "dns",
            102,
            dns={
                "type": "query",
                "rrname": "example.org",
                "rrtype": "A"
            }
        ),
        sur("flow", 103)
    ],

    zeek / "conn.log": [
        zlog("Z1", 443)
    ],

    zeek / "dns.log": [
        zlog(
            "Z2",
            53,
            query="example.org",
            qtype_name="A"
        )
    ],

    zeek / "http.log": [
        zlog(
            "Z3",
            80,
            method="GET",
            host="example.org",
            uri="/",
            version="1.1",
            status_code=200
        )
    ],

    system: [
        f"{stamp} lab sshd[701]: Failed password for demo "
        f"from {src} port 50003 ssh2",

        f"{stamp} lab sshd[702]: Accepted password for demo "
        f"from {src} port 50004 ssh2",

        f"{stamp} lab sudo[703]: demo : TTY=pts/0 ; "
        "PWD=/tmp ; USER=root ; COMMAND=/usr/bin/id",

        f"{stamp} lab service[704]: Test service started"
    ]
}

# Create empty input files before starting readers
for path in samples:
    path.touch()

print("[PASS] Synthetic input files prepared.")


# Expected source, event type, OCSF class and destinations
cases = {
    "101": (
        "suricata", "alert", 2004,
        "splunk wazuh local"
    ),
    "102": (
        "suricata", "dns", 4003,
        "graylog local"
    ),
    "103": (
        "suricata", "flow", 4001,
        "local"
    ),
    "Z1": (
        "zeek", "conn", 4001,
        "splunk"
    ),
    "Z2": (
        "zeek", "dns", 4003,
        "splunk graylog local"
    ),
    "Z3": (
        "zeek", "http", 4002,
        "graylog"
    ),
    "701": (
        "syslog", "authentication", 3002,
        "splunk wazuh local"
    ),
    "702": (
        "syslog", "authentication", 3002,
        "local"
    ),
    "703": (
        "syslog", "sudo", 0,
        "wazuh local"
    ),
    "704": (
        "syslog", "system", 0,
        "local"
    )
}


# Create individual routing rules
def rule(name, outputs, store, **filters):
    return {
        "name": name,
        "outputs": outputs.split(),
        "store": store,
        "filters": filters
    }


# Define routing configuration
rules = [
    rule(
        "Suricata Alerts",
        "splunk wazuh",
        True,
        source="suricata",
        event_type="alert"
    ),
    rule(
        "DNS Monitoring",
        "graylog",
        True,
        event_type="dns"
    ),
    rule(
        "Zeek DNS",
        "splunk graylog",
        False,
        source="zeek",
        event_type="dns"
    ),
    rule(
        "Zeek Connections",
        "splunk",
        False,
        source="zeek",
        event_type="conn"
    ),
    rule(
        "Zeek HTTP",
        "graylog",
        False,
        source="zeek",
        event_type="http"
    ),
    rule(
        "Authentication Failures",
        "splunk wazuh",
        True,
        source="syslog",
        event_type="authentication",
        regex=r"Failed\s+password"
    ),
    rule(
        "Sudo Monitoring",
        "wazuh",
        True,
        source="syslog",
        event_type="sudo"
    )
]


# Configure simulated SIEM destinations
names = ("splunk", "wazuh", "graylog")

config = {
    "inputs": {
        "suricata": {
            "enabled": True,
            "path": str(eve)
        },
        "zeek": {
            "enabled": True,
            "path": str(zeek)
        },
        "syslog": {
            "enabled": True,
            "paths": [str(system)]
        }
    },
    "storage": {
        "enabled": True,
        "path": str(storage)
    },
    "outputs": {
        name: {"enabled": True}
        for name in names
    },
    "routing": {
        "enabled": True,
        "rules": rules,
        "default": {
            "outputs": [],
            "store": True
        }
    }
}

cfg = root / "config.yaml"

cfg.write_text(
    yaml.safe_dump(config),
    encoding="utf-8"
)

print("[PASS] Multi-source routing configuration created.")


# Inject events after readers open their log files
read = LogReader.read_line
pending = samples.copy()


def feed(reader):
    line = read(reader)
    path = Path(reader.path)

    if (
        line is None
        and reader.file is not None
        and path in pending
    ):
        with path.open("a", encoding="utf-8") as stream:
            stream.write(
                "\n".join(pending.pop(path)) + "\n"
            )

    return line


# Identify normalized events
def key(event):
    if "raw_data" in event:
        return event["raw_data"].split(
            "[", 1
        )[1].split("]", 1)[0]

    return str(
        event["metadata"]["original_event_uid"]
    )


# Record received events
received = {
    name: []
    for name in names
}

seen = set()

original = secbridge.InputManager.read_events


# Stop processing after all expected inputs arrive
def finite(manager):
    for source, event in original(manager):

        uid = str(
            event.get("flow_id")
            or event.get("uid")
            or event.get("pid")
        )

        if uid in seen or uid not in cases:
            raise ValueError(
                f"Unexpected or duplicate input: {uid}"
            )

        if (source, event["event_type"]) != cases[uid][:2]:
            raise ValueError(
                f"Incorrect classification for {uid}: "
                f"{source}/{event['event_type']}"
            )

        seen.add(uid)

        yield source, event

        if len(seen) == len(cases):
            return


# Replace external SIEM handlers with local recorders
def recorder(name):

    def send(event, settings):
        received[name].append(event)

    return send


handlers = {
    name: recorder(name)
    for name in names
}

print("[INFO] Starting multi-source event processing...")


# Execute the SecBridge processing pipeline
with patch.object(LogReader, "read_line", feed), \
     patch.object(
         secbridge.InputManager,
         "read_events",
         finite
     ), \
     patch.dict(
         secbridge.OUTPUT_HANDLERS,
         handlers,
         clear=True
     ):

    secbridge.main(str(cfg))


# Verify all input events were processed
if seen != set(cases):
    raise SystemExit(
        f"Missing inputs: {set(cases) - seen}"
    )

print("[PASS] All expected input events received.")


# Read locally stored OCSF events
received["local"] = [
    json.loads(line)
    for line in storage.read_text(
        encoding="utf-8"
    ).splitlines()
]


# Verify normalized events and destination counts
actual = Counter()

for name, events in received.items():

    for event in events:

        uid = key(event)

        if (
            uid not in cases
            or event["class_uid"] != cases[uid][2]
        ):
            raise ValueError(
                f"Unexpected normalized event in {name}: {uid}"
            )

        actual[uid, name] += 1


# Display integration test results
print()
print("SecBridge Multi-Source Routing Results")
print("=" * 60)

failed = 0

for uid, (source, kind, _, targets) in cases.items():

    counts = {
        name: actual[uid, name]
        for name in received
        if actual[uid, name]
    }

    expected = dict(Counter(targets.split()))

    ok = counts == expected

    failed += int(not ok)

    status = "PASS" if ok else "FAIL"

    print(
        f"[{status}] {source}/{kind} "
        f"({uid}): {counts}"
    )

    if not ok:
        print(f"       Expected: {expected}")


# Display final summary
print("=" * 60)
print(f"Passed: {len(cases) - failed}/{len(cases)}")
print(f"Failed: {failed}")
print("Destinations: Simulated SIEM handlers")
print()

sys.exit(int(bool(failed)))
PY

pass "Multi-source routing integration test completed successfully."
