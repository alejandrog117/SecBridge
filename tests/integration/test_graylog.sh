#!/usr/bin/env bash

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

trap cleanup EXIT

echo "=================================="
echo "SecBridge Graylog Integration Test"
echo "=================================="

# Graylog connection settings
read -r -p "Graylog URL [http://localhost:9000]: " GRAYLOG_URL
GRAYLOG_URL="${GRAYLOG_URL:-http://localhost:9000}"
GRAYLOG_URL="${GRAYLOG_URL%/}"

# Automatically append the API path if missing
if [[ "$GRAYLOG_URL" != */api ]]; then
    GRAYLOG_URL="$GRAYLOG_URL/api"
fi

read -r -p "Graylog GELF host [127.0.0.1]: " GRAYLOG_HOST
GRAYLOG_HOST="${GRAYLOG_HOST:-127.0.0.1}"

read -r -p "Graylog GELF port [12201]: " GRAYLOG_PORT
GRAYLOG_PORT="${GRAYLOG_PORT:-12201}"

read -r -p "Graylog username [admin]: " GRAYLOG_USER
GRAYLOG_USER="${GRAYLOG_USER:-admin}"

read -r -s -p "Graylog password: " GRAYLOG_PASSWORD
echo

# Validate connection settings
[[ -n "$GRAYLOG_PASSWORD" ]] ||
    fail "Graylog password is required."

[[ "$GRAYLOG_PORT" =~ ^[0-9]{1,5}$ ]] ||
    fail "Invalid Graylog port."

(( 10#$GRAYLOG_PORT >= 1 && 10#$GRAYLOG_PORT <= 65535 )) ||
    fail "Graylog port must be between 1 and 65535."

# Configure API connection
CURL_OPTIONS=(
    --silent
    --show-error
    --fail
    --connect-timeout 5
    --max-time 10
    -H "Accept: application/json"
    -H "X-Requested-By: SecBridge"
)

if [[ "$GRAYLOG_URL" == https://* ]]; then

    read -r -p "Verify SSL certificates? [Y/n]: " SSL_CHOICE

    if [[ "$SSL_CHOICE" == "n" || "$SSL_CHOICE" == "N" ]]; then
        CURL_OPTIONS+=(--insecure)
    fi

elif [[ "$GRAYLOG_URL" != http://localhost:* &&
        "$GRAYLOG_URL" != http://127.0.0.1:* ]]; then

    fail "Use HTTPS for remote Graylog API connections."

fi

# Prepare SecBridge
check_dependencies

# Verify Graylog API connection
info "Checking Graylog API connection..."

curl "${CURL_OPTIONS[@]}" \
    --user "$GRAYLOG_USER:$GRAYLOG_PASSWORD" \
    "$GRAYLOG_URL/system" > /dev/null ||
    fail "Unable to connect to Graylog API."

pass "Graylog API connection successful."

prepare_environment

# Create isolated test configuration
"$PYTHON" - \
    "$CONFIG_FILE" \
    "$SYSLOG_FILE" \
    "$STORAGE_FILE" \
    "$GRAYLOG_HOST" \
    "$GRAYLOG_PORT" <<'PY'
import sys
import yaml

path, syslog, storage, host, port = sys.argv[1:]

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
        "splunk": {"enabled": False},
        "wazuh": {"enabled": False},
        "graylog": {
            "enabled": True,
            "host": host,
            "port": int(port),
            "protocol": "udp",
            "compression": True,
            "chunking": True
        }
    }
}

with open(path, "w", encoding="utf-8") as file:
    yaml.safe_dump(config, file)
PY

# Start connector and generate test event
start_secbridge
generate_event
verify_local_storage

# Verify the indexed Graylog event
verify_graylog() {

    local elapsed=0
    local response
    local query

    query="source:SecBridge AND full_message:\"$TEST_ID\""

    info "Waiting for event to appear in Graylog..."

    while (( elapsed < TEST_TIMEOUT )); do

        if response=$(
            curl "${CURL_OPTIONS[@]}" \
                --user "$GRAYLOG_USER:$GRAYLOG_PASSWORD" \
                --get \
                "$GRAYLOG_URL/search/universal/relative" \
                --data-urlencode "query=$query" \
                --data-urlencode "range=900" \
                --data-urlencode "limit=10"
        ); then

            if printf '%s\n' "$response" |
                "$PYTHON" -c '
import json
import sys

test_id = sys.argv[1]

try:
    response = json.load(sys.stdin)
except (ValueError, TypeError):
    print(
        "[WARN] Graylog returned an invalid JSON response.",
        file=sys.stderr
    )
    sys.exit(1)

if not isinstance(response, dict):
    print(
        "[WARN] Unexpected Graylog response format.",
        file=sys.stderr
    )
    sys.exit(1)

for result in response.get("messages", []):

    message = result.get("message", {})

    try:
        event = json.loads(
            message.get("full_message", "{}")
        )
    except (ValueError, TypeError):
        continue

    if (
        test_id in json.dumps(event)
        and event.get("class_uid") == 0
        and event.get("category_uid") == 0
        and event.get("metadata", {}).get(
            "product", {}
        ).get("name") == "Syslog"
        and event.get("metadata", {}).get(
            "version"
        ) == "1.7.0"
    ):
        sys.exit(0)

sys.exit(1)
' "$TEST_ID"
            then

                pass "OCSF event successfully indexed in Graylog."
                pass "OCSF fields verified."

                return 0

            fi
        fi

        sleep 2
        elapsed=$((elapsed + 2))

    done

    cat "$CONNECTOR_LOG"

    fail "Timed out waiting for Graylog event."
}

verify_graylog

echo
echo "=================================="
echo "Graylog Integration Test: PASSED"
echo "=================================="
