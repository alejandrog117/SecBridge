#!/usr/bin/env bash

set -euo pipefail

# Load shared integration testing functions
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

trap cleanup EXIT

info "SecBridge Routing Integration Test"

check_dependencies
prepare_environment

export PYTHONPATH="$PROJECT_ROOT/src"

# Generate isolated routing configuration
"$PYTHON" - "$CONFIG_FILE" "$SYSLOG_FILE" "$STORAGE_FILE" <<'PY'
import sys
import yaml

config_file, syslog_file, storage_file = sys.argv[1:]

config = {
    "inputs": {
        "syslog": {
            "enabled": True,
            "paths": [syslog_file]
        }
    },
    "storage": {
        "enabled": True,
        "path": storage_file
    },
    "outputs": {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": True},
        "graylog": {"enabled": True}
    },
    "routing": {
        "enabled": True,
        "rules": [
            {
                "name": "Single Destination",
                "filters": {
                    "source": "syslog",
                    "regex": "ROUTE_SINGLE"
                },
                "outputs": ["splunk"],
                "store": True
            },
            {
                "name": "Multiple Destinations",
                "filters": {
                    "source": "syslog",
                    "regex": "ROUTE_MULTI"
                },
                "outputs": ["splunk", "wazuh"],
                "store": True
            },
            {
                "name": "Forward Only",
                "filters": {
                    "regex": "ROUTE_FORWARD"
                },
                "outputs": ["graylog"],
                "store": False
            },
            {
                "name": "Storage Only",
                "filters": {
                    "regex": "ROUTE_STORE"
                },
                "outputs": [],
                "store": True
            },
            {
                "name": "Overlap One",
                "filters": {
                    "regex": "ROUTE_OVERLAP"
                },
                "outputs": ["splunk", "wazuh"],
                "store": False
            },
            {
                "name": "Overlap Two",
                "filters": {
                    "regex": "ROUTE_OVERLAP"
                },
                "outputs": ["splunk", "graylog"],
                "store": True
            },
            {
                "name": "Discard Event",
                "filters": {
                    "regex": "ROUTE_DROP"
                },
                "outputs": [],
                "store": False
            },
            {
                "name": "Authentication Failure",
                "filters": {
                    "source": "syslog",
                    "regex": r"Failed\s+password"
                },
                "outputs": ["wazuh"],
                "store": True
            }
        ],
        "default": {
            "outputs": [],
            "store": True
        }
    }
}

with open(config_file, "w", encoding="utf-8") as file:
    yaml.safe_dump(config, file)

print("[PASS] Routing configuration created.")
PY

# Start SecBridge with isolated recording destinations
info "Starting SecBridge routing test..."

"$PYTHON" -u - "$CONFIG_FILE" "$TEST_DIR" \
    > "$CONNECTOR_LOG" 2>&1 <<'PY' &
import json
import sys
from pathlib import Path

import secbridge
from outputs.manager import OUTPUT_HANDLERS

config_file, test_dir = sys.argv[1:]
test_dir = Path(test_dir)


def recording_handler(destination):
    """Record normalized events for destination verification."""

    def send(event, settings):
        path = test_dir / f"{destination}.jsonl"

        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event) + "\n")

    return send


for destination in ("splunk", "wazuh", "graylog"):
    OUTPUT_HANDLERS[destination] = recording_handler(destination)

secbridge.main(config_file)
PY

SECBRIDGE_PID=$!

sleep 2

if ! kill -0 "$SECBRIDGE_PID" 2>/dev/null; then
    cat "$CONNECTOR_LOG"
    fail "SecBridge failed to start."
fi

pass "SecBridge started with isolated destinations."

# Generate synthetic Syslog events
generate_routing_event() {
    local message="$1"
    local timestamp

    timestamp="$(date -u +%Y-%m-%dT%H:%M:%S.%6N+00:00)"

    printf '%s %s secbridge_test: %s %s\n' \
        "$timestamp" \
        "$(hostname)" \
        "$TEST_ID" \
        "$message" >> "$SYSLOG_FILE"

    info "Generated event: $message"
}

generate_routing_event "ROUTE_SINGLE"
generate_routing_event "ROUTE_MULTI"
generate_routing_event "ROUTE_FORWARD"
generate_routing_event "ROUTE_STORE"
generate_routing_event "ROUTE_OVERLAP"
generate_routing_event "ROUTE_DROP"
generate_routing_event "ROUTE_AUTH Failed password for testuser"
generate_routing_event "ROUTE_DEFAULT"

# Final marker confirms the input stream was processed
generate_routing_event "ROUTE_COMPLETE"

info "Waiting for event processing..."

deadline=$((SECONDS + TEST_TIMEOUT))

while ! grep -q "ROUTE_COMPLETE" "$STORAGE_FILE" 2>/dev/null; do

    if ! kill -0 "$SECBRIDGE_PID" 2>/dev/null; then
        cat "$CONNECTOR_LOG"
        fail "SecBridge stopped unexpectedly."
    fi

    if (( SECONDS >= deadline )); then
        cat "$CONNECTOR_LOG"
        fail "Timed out waiting for routing events."
    fi

    sleep 1
done

pass "Event processing completed."

# Verify routing decisions
info "Verifying routing results..."

"$PYTHON" - "$TEST_DIR" "$STORAGE_FILE" "$TEST_ID" <<'PY'
import json
import sys
from pathlib import Path

test_dir = Path(sys.argv[1])
storage_file = Path(sys.argv[2])
test_id = sys.argv[3]

files = {
    "splunk": test_dir / "splunk.jsonl",
    "wazuh": test_dir / "wazuh.jsonl",
    "graylog": test_dir / "graylog.jsonl",
    "storage": storage_file
}


def read_events(path):
    """Read recorded events from a JSONL file."""

    if not path.exists():
        return []

    with path.open(encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


events = {
    name: read_events(path)
    for name, path in files.items()
}

scenarios = {
    "ROUTE_SINGLE": (
        "Single destination routing",
        {"splunk", "storage"}
    ),
    "ROUTE_MULTI": (
        "Multiple destination routing",
        {"splunk", "wazuh", "storage"}
    ),
    "ROUTE_FORWARD": (
        "Forwarding without local storage",
        {"graylog"}
    ),
    "ROUTE_STORE": (
        "Local storage only",
        {"storage"}
    ),
    "ROUTE_OVERLAP": (
        "Overlapping rules and duplicate prevention",
        {"splunk", "wazuh", "graylog", "storage"}
    ),
    "ROUTE_DROP": (
        "Event discard",
        set()
    ),
    "ROUTE_AUTH": (
        "Regex-based authentication routing",
        {"wazuh", "storage"}
    ),
    "ROUTE_DEFAULT": (
        "Default routing behavior",
        {"storage"}
    )
}

failures = 0

print()
print("SecBridge Routing Integration Results")
print("=" * 48)

for marker, (description, expected) in scenarios.items():

    errors = []

    for destination, records in events.items():

        matches = [
            event for event in records
            if test_id in json.dumps(event)
            and marker in json.dumps(event)
        ]

        expected_count = 1 if destination in expected else 0

        if len(matches) != expected_count:
            errors.append(
                f"{destination}: expected {expected_count}, "
                f"received {len(matches)}"
            )

        for event in matches:
            if "class_uid" not in event:
                errors.append(
                    f"{destination}: missing OCSF class_uid"
                )

    if errors:
        failures += 1
        print(f"[FAIL] {description}")

        for error in errors:
            print(f"       {error}")

    else:
        print(f"[PASS] {description}")

print("=" * 48)

total = len(scenarios)

print(f"Passed: {total - failures}/{total}")
print(f"Failed: {failures}")
print()

if failures:
    sys.exit(1)
PY

pass "Routing integration test completed successfully."
