#!/usr/bin/env bash

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

trap cleanup EXIT

# Splunk connection settings
read -r -p "Splunk HEC URL: " SPLUNK_HEC_URL
read -r -p "Splunk Management URL: " SPLUNK_API_URL
read -r -p "Splunk username: " SPLUNK_USERNAME
read -r -p "Splunk index [secbridge]: " SPLUNK_INDEX

SPLUNK_INDEX="${SPLUNK_INDEX:-secbridge}"

read -r -s -p "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo

read -r -s -p "Splunk password: " SPLUNK_PASSWORD
echo

export SPLUNK_HEC_TOKEN

read -r -p "Verify SSL certificates? [Y/n]: " SSL_CHOICE

VERIFY_SSL=true
CURL_SSL=()

if [[ "$SSL_CHOICE" == "n" || "$SSL_CHOICE" == "N" ]]; then
    VERIFY_SSL=false
    CURL_SSL=(-k)
fi

# Validate connection settings
[[ -n "$SPLUNK_HEC_TOKEN" ]] ||
    fail "HEC token is required."

[[ -n "$SPLUNK_USERNAME" && -n "$SPLUNK_PASSWORD" ]] ||
    fail "Splunk credentials are required."

[[ "$SPLUNK_INDEX" =~ ^[a-zA-Z0-9_-]+$ ]] ||
    fail "Invalid Splunk index."

[[ "$SPLUNK_HEC_URL" == https://* ]] ||
    fail "An HTTPS HEC URL is required."

[[ "$SPLUNK_API_URL" == https://* ]] ||
    fail "An HTTPS management URL is required."

# Prepare SecBridge
check_dependencies
prepare_environment

# Create isolated test configuration
"$PYTHON" - "$CONFIG_FILE" "$SYSLOG_FILE" \
    "$STORAGE_FILE" "$SPLUNK_HEC_URL" "$VERIFY_SSL" <<'PY'
import sys
import yaml

path, syslog, storage, url, verify = sys.argv[1:]

config = {
    "inputs": {
        "suricata": {"enabled": False},
        "zeek": {"enabled": False},
        "syslog": {
            "enabled": True,
            "paths": [syslog]
        }
    },
    "storage": {
        "enabled": True,
        "path": storage
    },
    "outputs": {
        "splunk": {
            "enabled": True,
            "url": url,
            "token_env": "SPLUNK_HEC_TOKEN",
            "verify_ssl": verify == "true"
        },
        "wazuh": {"enabled": False},
        "graylog": {"enabled": False}
    }
}

with open(path, "w", encoding="utf-8") as file:
    yaml.safe_dump(config, file)
PY

# Start connector and generate test event
start_secbridge
generate_event
verify_local_storage

# Search Splunk for the unique event
verify_splunk() {
    local elapsed=0
    local response
    local search

    search="search index=$SPLUNK_INDEX source=\"SecBridge\" \"$TEST_ID\" | head 1"

    info "Waiting for event to appear in Splunk..."

    while (( elapsed < TEST_TIMEOUT )); do

        if response=$(
            curl "${CURL_SSL[@]}" \
                --silent \
                --show-error \
                --fail \
                --connect-timeout 5 \
                --max-time 10 \
                --user "$SPLUNK_USERNAME:$SPLUNK_PASSWORD" \
                "${SPLUNK_API_URL%/}/services/search/v2/jobs/export" \
                --data-urlencode "search=$search" \
                --data-urlencode "earliest_time=-15m" \
                -d output_mode=json
        ); then

            if printf '%s\n' "$response" |
                "$PYTHON" -c '
import json
import sys

test_id = sys.argv[1]

for line in sys.stdin:
    try:
        result = json.loads(line).get("result", {})
        event = json.loads(result.get("_raw", "{}"))

        if (
            test_id in json.dumps(event)
            and event.get("class_uid") == 0
            and event.get("metadata", {}).get(
                "product", {}
            ).get("name") == "Syslog"
            and event.get("metadata", {}).get(
                "version"
            ) == "1.7.0"
        ):
            sys.exit(0)

    except (ValueError, TypeError):
        continue

sys.exit(1)
' "$TEST_ID"
            then
                pass "OCSF event successfully indexed in Splunk."
                return 0
            fi
        fi

        sleep 2
        elapsed=$((elapsed + 2))
    done

    cat "$CONNECTOR_LOG"
    fail "Timed out waiting for Splunk event."
}

verify_splunk

echo
echo "=================================="
echo "Splunk Integration Test: PASSED"
echo "=================================="
