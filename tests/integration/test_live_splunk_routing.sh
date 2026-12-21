#!/usr/bin/env bash

set -euo pipefail

# Load shared integration testing functions
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

trap cleanup EXIT

info "SecBridge Live Splunk Routing Integration Test"

check_dependencies
prepare_environment

# Request Splunk configuration
read -rp "Splunk HEC URL: " SPLUNK_URL

read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo

read -rp "Verify SSL certificates? [Y/n]: " VERIFY_SSL

[[ -n "$SPLUNK_HEC_TOKEN" ]] ||
    fail "Missing Splunk HEC token."

export SPLUNK_HEC_TOKEN

cd "$PROJECT_ROOT"

PYTHONPATH="$PROJECT_ROOT/src" timeout 90s "$PYTHON" -u - \
    "$TEST_DIR" \
    "$SPLUNK_URL" \
    "$VERIFY_SSL" \
    "$TEST_ID" <<'PY'

import json
import sys
import secrets
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import yaml
import secbridge

from inputs.log_reader import LogReader
from outputs.splunk import send_to_splunk


# Test environment
root = Path(sys.argv[1])
url = sys.argv[2]
verify_ssl = sys.argv[3].lower() != "n"
test_id = sys.argv[4]

parsed = urlsplit(url)

if (
    parsed.scheme != "https"
    or not parsed.hostname
    or parsed.username
    or parsed.password
    or parsed.query
    or parsed.fragment
):
    raise ValueError("A valid HTTPS Splunk URL is required.")

eve = root / "eve.json"
syslog = root / "syslog.log"
storage = root / "normalized.jsonl"
config_file = root / "config.yaml"

eve.touch()
syslog.touch()

stamp = datetime.now(timezone.utc).isoformat(
    timespec="microseconds"
)

# Generate unique numeric Suricata identifiers
base = 100000000000 + secrets.randbelow(800000000000)

alert_id = base + 1
dns_id = base + 2
flow_id = base + 3


# Generate synthetic Suricata events
def suricata_event(event_type, flow_id, **extra):
    dns = event_type == "dns"

    return json.dumps({
        "timestamp": stamp,
        "event_type": event_type,
        "flow_id": flow_id,
        "src_ip": "192.0.2.10",
        "dest_ip": "198.51.100.20",
        "src_port": 50100,
        "dest_port": 53 if dns else 443,
        "proto": "UDP" if dns else "TCP",
        **extra
    })


# Define five test events
samples = {
    eve: [
        suricata_event(
            "alert",
            alert_id,
            alert={
                "signature_id": 100001,
                "signature": f"{test_id} Alert",
                "severity": 2,
                "category": "Routing Test"
            }
        ),
        suricata_event(
            "dns",
            dns_id,
            dns={
                "type": "query",
                "rrname": "example.org",
                "rrtype": "A"
            }
        ),
        suricata_event(
            "flow",
            flow_id
        )
    ],

    syslog: [
        f"{stamp} lab sshd[701]: Failed password for "
        f"demo from 192.0.2.10 port 50003 ssh2 {test_id}",

        f"{stamp} lab sshd[702]: Accepted password for "
        f"demo from 192.0.2.10 port 50004 ssh2 {test_id}"
    ]
}


# Configure live Splunk routing
config = {
    "inputs": {
        "suricata": {
            "enabled": True,
            "path": str(eve)
        },
        "syslog": {
            "enabled": True,
            "paths": [str(syslog)]
        }
    },

    "storage": {
        "enabled": True,
        "path": str(storage)
    },

    "outputs": {
        "splunk": {
            "enabled": True,
            "url": url,
            "token_env": "SPLUNK_HEC_TOKEN",
            "verify_ssl": verify_ssl
        }
    },

    "routing": {
        "enabled": True,
        "rules": [
            {
                "name": "Suricata Alerts",
                "filters": {
                    "source": "suricata",
                    "event_type": "alert"
                },
                "outputs": ["splunk"],
                "store": True
            },
            {
                "name": "Suricata DNS",
                "filters": {
                    "source": "suricata",
                    "event_type": "dns"
                },
                "outputs": [],
                "store": True
            },
            {
                "name": "Suricata Flow",
                "filters": {
                    "source": "suricata",
                    "event_type": "flow"
                },
                "outputs": ["splunk"],
                "store": False
            },
            {
                "name": "Failed Authentication",
                "filters": {
                    "source": "syslog",
                    "event_type": "authentication",
                    "regex": r"Failed\s+password"
                },
                "outputs": ["splunk"],
                "store": True
            }
        ],

        "default": {
            "outputs": [],
            "store": True
        }
    }
}

config_file.write_text(
    yaml.safe_dump(config),
    encoding="utf-8"
)

print("[PASS] Live routing configuration created.")


# Feed test events after each reader opens its file
original_read = LogReader.read_line
pending = samples.copy()


def feed(reader):
    line = original_read(reader)
    path = Path(reader.path)

    if (
        line is None
        and reader.file is not None
        and path in pending
    ):
        with path.open("a", encoding="utf-8") as file:
            file.write(
                "\n".join(pending.pop(path)) + "\n"
            )

    return line


# Identify normalized events
def event_key(event):
    if "raw_data" in event:
        return event["raw_data"].split(
            "[", 1
        )[1].split("]", 1)[0]

    return str(
        event["metadata"]["original_event_uid"]
    )


# Track actual Splunk HEC acceptance
forwarded = []
attempted = []


def live_splunk_handler(event, settings):
    uid = event_key(event)

    attempted.append(uid)

    # Use the real Splunk output handler
    send_to_splunk(event, settings)

    forwarded.append(uid)


# Stop after all five events are processed
original_events = secbridge.InputManager.read_events

seen = set()

expected_inputs = {
    str(alert_id),
    str(dns_id),
    str(flow_id),
    "701",
    "702"
}


def finite(manager):
    for source, event in original_events(manager):

        uid = str(
            event.get("flow_id")
            or event.get("pid")
        )

        if uid not in expected_inputs or uid in seen:
            raise ValueError(
                f"Unexpected input event: {uid}"
            )

        seen.add(uid)

        yield source, event

        if seen == expected_inputs:
            return


# Execute real SecBridge routing and Splunk forwarding
with patch.object(LogReader, "read_line", feed), \
     patch.object(
         secbridge.InputManager,
         "read_events",
         finite
     ), \
     patch.dict(
         secbridge.OUTPUT_HANDLERS,
         {"splunk": live_splunk_handler}
     ):

    secbridge.main(str(config_file))


if seen != expected_inputs:
    raise SystemExit("Missing input events.")


# Inspect local OCSF storage
stored = [
    event_key(json.loads(line))
    for line in storage.read_text(
        encoding="utf-8"
    ).splitlines()
]


# Expected routing decisions
cases = {
    str(alert_id): (
        "Suricata Alert", 1, 1
    ),
    str(dns_id): (
        "Suricata DNS", 0, 1
    ),
    str(flow_id): (
        "Suricata Flow", 1, 0
    ),
    "701": (
        "Failed Authentication", 1, 1
    ),
    "702": (
        "Successful Authentication", 0, 1
    )
}

attempt_counts = Counter(attempted)
forward_counts = Counter(forwarded)
storage_counts = Counter(stored)

failed = 0

print()
print("SecBridge Live Splunk Routing Results")
print("=" * 60)

for uid, (description, splunk, local) in cases.items():

    success = (
        attempt_counts[uid] == splunk
        and forward_counts[uid] == splunk
        and storage_counts[uid] == local
    )

    status = "PASS" if success else "FAIL"

    if not success:
        failed += 1

    print(
        f"[{status}] {description}: "
        f"HEC={forward_counts[uid]}, "
        f"Storage={storage_counts[uid]}"
    )


print("=" * 60)
print(f"Passed: {len(cases) - failed}/{len(cases)}")
print(f"Failed: {failed}")
print(f"HEC accepted: {len(forwarded)}")
print(f"Stored locally: {len(stored)}")

print()
print("Copy this search into Splunk:")
print()

print(
    f'index=secbridge source="SecBridge" '
    f'("{test_id}" OR "{alert_id}" '
    f'OR "{dns_id}" OR "{flow_id}")'
)

print()
print("Expected indexed events: 3")
print("Confirm indexing using Splunk Search.")

if failed:
    sys.exit(1)

PY

unset SPLUNK_HEC_TOKEN

pass "Live routing and HEC acceptance checks completed."
