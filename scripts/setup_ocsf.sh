
#!/usr/bin/env bash

set -euo pipefail

# Project paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OCSF_DIR="$PROJECT_ROOT/ocsf"
SCHEMA_DIR="$OCSF_DIR/schema"
TOOLKIT_DIR="$OCSF_DIR/toolkit"
VENV_DIR="$PROJECT_ROOT/.venv"

# Supported versions
PYTHON_VERSION="3.14"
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
for command in git curl tar; do
    if ! command -v "$command" >/dev/null 2>&1; then
        echo "Error: $command is not installed."
        exit 1
    fi
done

# Check Python compatibility
python_compatible() {
    "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 14) else 1)' \
        >/dev/null 2>&1
}

echo "[1/6] Preparing Python environment..."

# Verify existing virtual environment
if [[ -d "$VENV_DIR" ]]; then

    if ! python_compatible "$VENV_DIR/bin/python"; then
        echo "Error: Existing virtual environment is incompatible."
        echo "Python $PYTHON_VERSION or newer is required."
        echo "Move the existing .venv directory and rerun setup."
        exit 1
    fi

    echo "Compatible virtual environment already exists."

else

    PYTHON_BIN=""

    # Detect compatible system Python
    for candidate in python3 python3.14; do
        if command -v "$candidate" >/dev/null 2>&1; then
            if python_compatible "$candidate"; then
                PYTHON_BIN="$(command -v "$candidate")"
                break
            fi
        fi
    done

    # Use system Python when compatible
    if [[ -n "$PYTHON_BIN" ]]; then

        echo "Using compatible Python: $PYTHON_BIN"

        if ! "$PYTHON_BIN" -m venv "$VENV_DIR"; then
            echo "Error: Unable to create virtual environment."
            echo "Install venv support for your Python version."
            exit 1
        fi

    else

        echo "Compatible system Python was not found."
        echo "Python $PYTHON_VERSION or newer is required."

        # Include the default uv installation directory
        export PATH="$HOME/.local/bin:$PATH"

        # Install uv only with user approval
        if ! command -v uv >/dev/null 2>&1; then

            echo "uv can install Python without replacing system Python."

            read -r -p "Install uv? [y/N]: " choice

            if [[ "$choice" != "y" && "$choice" != "Y" ]]; then
                echo "Setup cancelled. Install Python $PYTHON_VERSION or newer."
                exit 1
            fi

            INSTALLER="$(mktemp)"

            curl -fsSL https://astral.sh/uv/install.sh -o "$INSTALLER"

            sh "$INSTALLER"

            rm -f "$INSTALLER"
        fi

        if ! command -v uv >/dev/null 2>&1; then
            echo "Error: uv installation could not be verified."
            exit 1
        fi

        # Install compatible Python and create virtual environment
        uv python install "$PYTHON_VERSION"

        uv venv --python "$PYTHON_VERSION" --seed "$VENV_DIR"

    fi
fi

# Verify and activate virtual environment
if ! python_compatible "$VENV_DIR/bin/python"; then
    echo "Error: Compatible Python environment could not be verified."
    exit 1
fi

source "$VENV_DIR/bin/activate"

python --version

if ! python -m pip --version >/dev/null 2>&1; then
    echo "Error: pip is unavailable in the virtual environment."
    exit 1
fi

# Install Python dependencies
echo "[2/6] Installing Python dependencies..."

python -m pip install -r requirements-dev.txt

# Create OCSF directories
mkdir -p "$OCSF_DIR" "$TOOLKIT_DIR"

# Download official schema
echo "[3/6] Preparing OCSF schema..."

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
echo "[4/6] Compiling OCSF schema..."

ocsf-schema-compiler "$SCHEMA_DIR" > "$SCHEMA_FILE.tmp"

python -m json.tool "$SCHEMA_FILE.tmp" > /dev/null

mv "$SCHEMA_FILE.tmp" "$SCHEMA_FILE"

# Download OCSF Toolkit
echo "[5/6] Preparing OCSF Toolkit..."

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
echo "[6/6] Verifying installation..."

"$TOOLKIT_PATH" --version

echo "Running official OCSF compliance tests..."

unset OCSF_SCHEMA_PATH

python -m pytest tests/test_ocsf_compliance.py -v

echo "=================================="
echo "OCSF setup completed successfully."
echo "=================================="
echo "Python: $(python --version)"
echo "Schema: $SCHEMA_FILE"
echo "Toolkit: $TOOLKIT_PATH"
