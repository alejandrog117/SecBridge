#!/usr/bin/env bash

set -euo pipefail

# Project paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OCSF_DIR="$PROJECT_ROOT/ocsf"
SCHEMA_DIR="$OCSF_DIR/schema"
TOOLKIT_DIR="$OCSF_DIR/toolkit"

# Supported versions
SCHEMA_VERSION="1.7.0"
TOOLKIT_VERSION="v0.9.0"

SCHEMA_FILE="$OCSF_DIR/ocsf-schema-$SCHEMA_VERSION.json"

TOOLKIT_NAME="ocsf-toolkit_${TOOLKIT_VERSION}_linux_amd64"
TOOLKIT_PATH="$TOOLKIT_DIR/$TOOLKIT_NAME/ocsf-toolkit"

SCHEMA_URL="https://github.com/ocsf/ocsf-schema.git"
TOOLKIT_URL="https://github.com/ocsf/ocsf-toolkit/releases/download/$TOOLKIT_VERSION/$TOOLKIT_NAME.tar.gz"

cd "$PROJECT_ROOT"

echo "=================================="
echo "SecBridge OCSF Setup"
echo "=================================="

# Check supported operating system
if [[ "$(uname -s)" != "Linux" || "$(uname -m)" != "x86_64" ]]; then
    echo "Error: This script currently supports Linux AMD64."
    exit 1
fi

# Check system dependencies
for command in python3 git curl tar; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Error: $command is not installed."
        exit 1
    fi
done

# Create virtual environment if needed
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

source .venv/bin/activate

# Install Python dependencies
echo "[1/5] Installing Python dependencies..."

python -m pip install -r requirements-dev.txt

# Create OCSF directories
mkdir -p "$OCSF_DIR" "$TOOLKIT_DIR"

# Download official schema
echo "[2/5] Preparing OCSF schema..."

if [ ! -d "$SCHEMA_DIR/.git" ]; then
    git clone \
        --depth 1 \
        --branch "$SCHEMA_VERSION" \
        "$SCHEMA_URL" \
        "$SCHEMA_DIR"
else
    CURRENT_TAG="$(git -C "$SCHEMA_DIR" describe --tags --exact-match 2>/dev/null || true)"

    if [ "$CURRENT_TAG" != "$SCHEMA_VERSION" ]; then
        echo "Error: Existing schema is not version $SCHEMA_VERSION."
        exit 1
    fi

    echo "Correct schema version already installed."
fi

# Compile schema
echo "[3/5] Compiling OCSF schema..."

ocsf-schema-compiler "$SCHEMA_DIR" > "$SCHEMA_FILE.tmp"

python -m json.tool "$SCHEMA_FILE.tmp" > /dev/null

mv "$SCHEMA_FILE.tmp" "$SCHEMA_FILE"

# Download OCSF Toolkit
echo "[4/5] Preparing OCSF Toolkit..."

if [ ! -f "$TOOLKIT_PATH" ]; then
    ARCHIVE="$TOOLKIT_DIR/$TOOLKIT_NAME.tar.gz"

    curl -fL "$TOOLKIT_URL" -o "$ARCHIVE"

    tar -xzf "$ARCHIVE" -C "$TOOLKIT_DIR"

    rm "$ARCHIVE"
else
    echo "OCSF Toolkit already installed."
fi

chmod +x "$TOOLKIT_PATH"

# Verify installation
echo "[5/5] Verifying installation..."

"$TOOLKIT_PATH" --version

echo "Running official OCSF compliance tests..."

unset OCSF_SCHEMA_PATH

python -m pytest tests/test_ocsf_compliance.py -v

echo "=================================="
echo "OCSF setup completed successfully."
echo "=================================="
echo "Schema: $SCHEMA_FILE"
echo "Toolkit: $TOOLKIT_PATH"
