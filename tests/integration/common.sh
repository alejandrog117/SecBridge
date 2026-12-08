#!/usr/bin/env bash

set -euo pipefail

# Project paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="$PROJECT_ROOT/.venv/bin/python"

TEST_DIR=""
TEST_ID=""
SYSLOG_FILE=""
STORAGE_FILE=""
CONFIG_FILE=""
CONNECTOR_LOG=""
SECBRIDGE_PID=""

# Test settings
TEST_TIMEOUT=60

# Display informational messages
info() {
    echo "[INFO] $*"
}

# Display successful results
pass() {
    echo "[PASS] $*"
}

# Display failures
fail() {
    echo "[FAIL] $*" >&2
    exit 1
}

# Check required commands
check_dependencies() {
    for command in curl git tar mktemp; do
        command -v "$command" >/dev/null 2>&1 ||
            fail "Missing dependency: $command"
    done

    info "Checking SecBridge dependencies..."

    if [[ ! -x "$PYTHON" ]]; then
        bash "$PROJECT_ROOT/scripts/setup_ocsf.sh"
    fi

    PYTHONPATH="$PROJECT_ROOT/src" "$PYTHON" -c \
        'from ocsf.validator import check_ocsf_dependencies; check_ocsf_dependencies()' ||
        fail "Run ./scripts/setup_ocsf.sh first."

    pass "SecBridge dependencies available."
}

# Create an isolated testing environment
prepare_environment() {
    TEST_DIR="$(mktemp -d)"
    TEST_ID="secbridge-test-$(date +%s)-$$"

    SYSLOG_FILE="$TEST_DIR/syslog.log"
    STORAGE_FILE="$TEST_DIR/normalized.jsonl"
    CONFIG_FILE="$TEST_DIR/config.yaml"
    CONNECTOR_LOG="$TEST_DIR/secbridge.log"

    touch "$SYSLOG_FILE"

    info "Test ID: $TEST_ID"
    info "Test directory: $TEST_DIR"
}

# Start SecBridge with the test configuration
start_secbridge() {
    [[ -f "$CONFIG_FILE" ]] ||
        fail "Test configuration not found."

    info "Starting SecBridge..."

    "$PYTHON" -u "$PROJECT_ROOT/src/secbridge.py" \
        --config "$CONFIG_FILE" \
        > "$CONNECTOR_LOG" 2>&1 &

    SECBRIDGE_PID=$!

    sleep 2

    if ! kill -0 "$SECBRIDGE_PID" 2>/dev/null; then
        cat "$CONNECTOR_LOG"
        fail "SecBridge failed to start."
    fi

    pass "SecBridge started."
}

# Generate a unique Syslog event
generate_event() {
    local timestamp

    timestamp="$(date -u +%Y-%m-%dT%H:%M:%S.%6N+00:00)"

    printf '%s %s secbridge_test: %s\n' \
        "$timestamp" \
        "$(hostname)" \
        "$TEST_ID" >> "$SYSLOG_FILE"

    info "Generated Syslog event: $TEST_ID"
}

# Verify local OCSF storage
verify_local_storage() {
    local elapsed=0

    info "Waiting for normalized OCSF event..."

    while (( elapsed < TEST_TIMEOUT )); do

        if [[ -f "$STORAGE_FILE" ]] &&
            "$PYTHON" - "$STORAGE_FILE" "$TEST_ID" <<'PY'
import json
import sys

path, test_id = sys.argv[1:]

with open(path, encoding="utf-8") as file:
    for line in file:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue

        if (
            test_id in json.dumps(event)
            and event.get("class_uid") == 0
            and event.get("metadata", {}).get(
                "product", {}
            ).get("name") == "Syslog"
        ):
            sys.exit(0)

sys.exit(1)
PY
        then
            pass "Normalized Syslog event stored locally."
            return 0
        fi

        sleep 1
        elapsed=$((elapsed + 1))
    done

    cat "$CONNECTOR_LOG"
    fail "Timed out waiting for normalized event."
}

# Stop SecBridge and remove temporary files
cleanup() {
    if [[ -n "$SECBRIDGE_PID" ]]; then
        if kill -0 "$SECBRIDGE_PID" 2>/dev/null; then
            kill "$SECBRIDGE_PID" 2>/dev/null || true
        fi

        wait "$SECBRIDGE_PID" 2>/dev/null || true
    fi

    if [[ -n "$TEST_DIR" && -d "$TEST_DIR" ]]; then
        rm -rf -- "$TEST_DIR"
    fi

    info "Test cleanup completed."
}
