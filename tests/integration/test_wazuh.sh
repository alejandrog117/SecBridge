#!/usr/bin/env bash

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

trap cleanup EXIT

echo "=================================="
echo "SecBridge Wazuh Integration Test"
echo "=================================="

check_dependencies

# Wazuh connection settings
read -r -p "Wazuh Indexer URL [https://localhost:9200]: " WAZUH_URL
WAZUH_URL="${WAZUH_URL:-https://localhost:9200}"
WAZUH_URL="${WAZUH_URL%/}"

read -r -p "Wazuh username [admin]: " WAZUH_USER
WAZUH_USER="${WAZUH_USER:-admin}"

read -r -s -p "Wazuh password: " WAZUH_PASSWORD
echo

read -r -p "Wazuh monitored JSONL file: " WAZUH_FILE

[[ -n "$WAZUH_FILE" ]] ||
    fail "Wazuh output file is required."

read -r -p "Verify SSL certificates? [Y/n]: " VERIFY_SSL

CURL_OPTIONS=(
    --silent
    --show-error
    --fail
    --connect-timeout 5
    --max-time 15
)

if [[ "$VERIFY_SSL" == "n" || "$VERIFY_SSL" == "N" ]]; then
    CURL_OPTIONS+=("--insecure")
fi

# Verify Wazuh Indexer connection
info "Checking Wazuh Indexer connection..."

curl "${CURL_OPTIONS[@]}" \
    -u "$WAZUH_USER:$WAZUH_PASSWORD" \
    "$WAZUH_URL/" > /dev/null ||
    fail "Unable to connect to Wazuh Indexer."

pass "Wazuh Indexer connection successful."

prepare_environment

# Generate isolated SecBridge configuration
"$PYTHON" - \
    "$CONFIG_FILE" \
    "$SYSLOG_FILE" \
    "$STORAGE_FILE" \
    "$WAZUH_FILE" <<'PY'
import sys
import yaml

config_file, syslog_file, storage_file, wazuh_file = sys.argv[1:]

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
        "wazuh": {
            "enabled": True,
            "path": wazuh_file
        }
    }
}

with open(config_file, "w", encoding="utf-8") as file:
    yaml.safe_dump(config, file)
PY

start_secbridge
generate_event
verify_local_storage

# Search for the unique test event
info "Waiting for Wazuh to index the event..."

QUERY="$("$PYTHON" - "$TEST_ID" <<'PY'
import json
import sys

print(json.dumps({
    "size": 10,
    "query": {
        "match_phrase": {
            "data.message": sys.argv[1]
        }
    }
}))
PY
)"

elapsed=0

while (( elapsed < TEST_TIMEOUT )); do

    if RESPONSE="$(curl "${CURL_OPTIONS[@]}" \
        -u "$WAZUH_USER:$WAZUH_PASSWORD" \
        -H "Content-Type: application/json" \
        -X POST \
        "$WAZUH_URL/wazuh-archives-*/_search" \
        -d "$QUERY")"; then

        if printf '%s' "$RESPONSE" |
            "$PYTHON" -c '
import json
import sys

test_id = sys.argv[1]
response = json.load(sys.stdin)

for hit in response.get("hits", {}).get("hits", []):
    event = hit.get("_source", {}).get("data", {})

    if (
        test_id in json.dumps(event)
        and str(event.get("class_uid")) == "0"
        and event.get("metadata", {}).get(
            "product", {}
        ).get("name") == "Syslog"
        and event.get("metadata", {}).get(
            "version"
        ) == "1.7.0"
    ):
        sys.exit(0)

sys.exit(1)
' "$TEST_ID"; then

            pass "Event successfully indexed by Wazuh."
            pass "OCSF fields verified."

            echo "=================================="
            echo "Wazuh Integration Test: PASSED"
            echo "=================================="

            exit 0
        fi
    fi

    sleep 2
    elapsed=$((elapsed + 2))

done

cat "$CONNECTOR_LOG"

fail "Timed out waiting for Wazuh event."
