
#!/usr/bin/env bash

set -euo pipefail

CONFIG_FILE="/etc/rsyslog.d/60-secbridge-forward.conf"
CERT_DIR="/etc/rsyslog.d/certs"

echo "=================================="
echo "SecBridge Rsyslog Sender Setup"
echo "=================================="

# Check administrator privileges
if [[ "$(id -u)" -ne 0 ]]; then
    echo "Please run this script using sudo."
    exit 1
fi

# Check supported package manager
if ! command -v apt-get >/dev/null 2>&1; then
    echo "Error: This script requires a Debian-based system."
    exit 1
fi

# Select transport protocol
echo
echo "Select a transport protocol:"
echo "1. Standard TCP"
echo "2. Encrypted TCP (mutual TLS)"

read -rp "Enter your choice [2]: " MODE
MODE="${MODE:-2}"

case "$MODE" in
    1) DEFAULT_PORT=5514 ;;
    2) DEFAULT_PORT=6514 ;;
    *)
        echo "Error: Invalid selection."
        exit 1
        ;;
esac

# Destination configuration
read -rp "SecBridge receiver IP address or hostname: " TARGET

if [[ ! "$TARGET" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]]; then
    echo "Error: Invalid receiver address."
    exit 1
fi

read -rp "Receiver port [$DEFAULT_PORT]: " PORT
PORT="${PORT:-$DEFAULT_PORT}"

if [[ ! "$PORT" =~ ^[0-9]{1,5}$ ]] ||
   (( 10#$PORT < 1 || 10#$PORT > 65535 )); then
    echo "Error: Invalid port."
    exit 1
fi

if [[ "$MODE" == "2" ]]; then

    read -rp "Receiver certificate hostname: " SERVER_NAME

    read -rp "Client hostname [$(hostname)]: " CLIENT_NAME
    CLIENT_NAME="${CLIENT_NAME:-$(hostname)}"

    for NAME in "$SERVER_NAME" "$CLIENT_NAME"; do
        if [[ ! "$NAME" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]]; then
            echo "Error: Invalid hostname."
            exit 1
        fi
    done
fi

# Protect existing configuration
if [[ -f "$CONFIG_FILE" ]]; then
    read -rp "Existing configuration found. Replace it? [y/N]: " CONFIRM

    if [[ "$CONFIRM" != "y" && "$CONFIRM" != "Y" ]]; then
        echo "Setup cancelled."
        exit 0
    fi
fi

# Install dependencies
echo "[1/4] Installing dependencies..."

apt-get update
apt-get install -y rsyslog rsyslog-gnutls openssl

# Prepare certificates
echo "[2/4] Preparing certificates..."

if [[ "$MODE" == "2" ]]; then

    install -d -o root -g root -m 0750 "$CERT_DIR"

    if [[ ! -f "$CERT_DIR/client.key" ]]; then

        if [[ -f "$CERT_DIR/client.crt" ]]; then
            echo "Error: Client certificate exists without its private key."
            exit 1
        fi

        umask 077

        openssl genrsa \
            -out "$CERT_DIR/client.key" 2048
    else
        echo "Reusing existing client private key."
    fi

    chmod 0600 "$CERT_DIR/client.key"

    if [[ ! -f "$CERT_DIR/client.crt" ]]; then

        openssl req -new \
            -key "$CERT_DIR/client.key" \
            -out "$CERT_DIR/client.csr" \
            -subj "/CN=$CLIENT_NAME"

        echo
        echo "Client certificate enrollment required."
        echo "CSR: $CERT_DIR/client.csr"
        echo
        echo "Have the receiver administrator sign the CSR."
        echo "Install the signed certificate at:"
        echo "$CERT_DIR/client.crt"
        echo
        echo "Install the trusted CA certificate at:"
        echo "$CERT_DIR/ca.crt"
        echo
        echo "Run this script again after enrollment."
        exit 0
    fi

    if [[ ! -f "$CERT_DIR/ca.crt" ]]; then
        echo "Error: CA certificate is missing."
        echo "Install it at $CERT_DIR/ca.crt"
        exit 1
    fi

    openssl verify \
        -purpose sslclient \
        -CAfile "$CERT_DIR/ca.crt" \
        "$CERT_DIR/client.crt"

    openssl x509 \
        -in "$CERT_DIR/client.crt" \
        -noout -checkhost "$CLIENT_NAME"

    if ! cmp -s \
        <(openssl pkey -in "$CERT_DIR/client.key" -pubout) \
        <(openssl x509 -in "$CERT_DIR/client.crt" -pubkey -noout); then

        echo "Error: Client certificate and private key do not match."
        exit 1
    fi

    # Allow Rsyslog to read the private key if it
    # uses the syslog service account.
    if getent passwd syslog >/dev/null &&
       getent group syslog >/dev/null; then

        chown root:syslog "$CERT_DIR"
        chmod 0750 "$CERT_DIR"

        chown root:syslog "$CERT_DIR/client.key"
        chmod 0640 "$CERT_DIR/client.key"
    fi

    chmod 0644 "$CERT_DIR/client.crt"
    chmod 0644 "$CERT_DIR/ca.crt"

else
    echo "TLS not selected. Skipping certificates."
fi

# Back up existing configuration
echo "[3/4] Generating forwarding configuration..."

BACKUP=""

if [[ -f "$CONFIG_FILE" ]]; then
    BACKUP="$CONFIG_FILE.bak.$(date +%Y%m%d-%H%M%S)"
    cp -p "$CONFIG_FILE" "$BACKUP"
    echo "Backup: $BACKUP"
fi

restore_config() {
    if [[ -n "$BACKUP" ]]; then
        cp -p "$BACKUP" "$CONFIG_FILE"
    else
        rm -f "$CONFIG_FILE"
    fi
}

# Standard TCP forwarding
if [[ "$MODE" == "1" ]]; then

    cat > "$CONFIG_FILE" <<EOF
# SecBridge Standard TCP Forwarding

*.* action(
    type="omfwd"
    target="$TARGET"
    port="$PORT"
    protocol="tcp"

    template="RSYSLOG_SyslogProtocol23Format"

    queue.type="LinkedList"
    action.resumeRetryCount="-1"
)
EOF

# Encrypted TCP forwarding
else

    cat > "$CONFIG_FILE" <<EOF
# SecBridge Encrypted Syslog Forwarding

global(
    DefaultNetstreamDriverCAFile="$CERT_DIR/ca.crt"
    DefaultNetstreamDriverCertFile="$CERT_DIR/client.crt"
    DefaultNetstreamDriverKeyFile="$CERT_DIR/client.key"
)

*.* action(
    type="omfwd"
    target="$TARGET"
    port="$PORT"
    protocol="tcp"

    StreamDriver="gtls"
    StreamDriverMode="1"
    StreamDriverAuthMode="x509/name"
    StreamDriverPermittedPeers="$SERVER_NAME"

    template="RSYSLOG_SyslogProtocol23Format"

    queue.type="LinkedList"
    action.resumeRetryCount="-1"
)
EOF

fi

chmod 0644 "$CONFIG_FILE"

# Validate configuration
echo "[4/4] Validating Rsyslog configuration..."

if ! rsyslogd -N1; then
    echo "Error: Configuration validation failed."
    restore_config
    echo "Previous configuration restored."
    exit 1
fi

# Restart Rsyslog
if ! systemctl restart rsyslog ||
   ! systemctl is-active --quiet rsyslog; then

    echo "Error: Rsyslog failed to start."
    restore_config
    systemctl restart rsyslog || true
    exit 1
fi

echo
echo "=================================="
echo "SecBridge sender setup completed."
echo "=================================="
echo "Receiver: $TARGET"
echo "Port: $PORT"

if [[ "$MODE" == "2" ]]; then
    echo "Transport: Mutual TLS"
    echo "Trusted receiver: $SERVER_NAME"
else
    echo "Transport: Standard TCP (unencrypted)"
fi

echo
echo "Generate a test event using:"
echo 'logger -t secbridge_test "SecBridge sender verification"'
