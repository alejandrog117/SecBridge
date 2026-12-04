#!/usr/bin/env bash

set -euo pipefail

CONFIG_FILE="/etc/rsyslog.d/30-secbridge-remote.conf"
CERT_DIR="/etc/rsyslog.d/certs"
LOG_DIR="/var/log/secbridge"
LOG_FILE="$LOG_DIR/remote.log"

echo "=================================="
echo "SecBridge Rsyslog Receiver Setup"
echo "=================================="

# Check administrator privileges
if [[ "$EUID" -ne 0 ]]; then
    echo "Please run this script using sudo."
    exit 1
fi

# Check supported package manager
if ! command -v apt-get >/dev/null 2>&1; then
    echo "Error: This script requires a Debian-based system."
    exit 1
fi

# Select transport
echo
echo "Select a transport protocol:"
echo "1. Standard TCP"
echo "2. Encrypted TCP (mutual TLS)"
echo "3. Both"

read -rp "Enter your choice [2]: " MODE
MODE="${MODE:-2}"

case "$MODE" in
    1|2|3) ;;
    *)
        echo "Error: Invalid selection."
        exit 1
        ;;
esac

# Network configuration
read -rp "Receiver IP address: " RECEIVER_IP

if [[ ! "$RECEIVER_IP" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "Error: Enter an IPv4 address."
    exit 1
fi

if ! ip -4 -o addr show | awk '{print $4}' | cut -d/ -f1 | grep -Fxq "$RECEIVER_IP"; then
    echo "Error: IP address is not assigned to this system."
    exit 1
fi

TCP_PORT=5514
TLS_PORT=6514

validate_port() {
    [[ "$1" =~ ^[0-9]{1,5}$ ]] &&
        (( 10#$1 >= 1 && 10#$1 <= 65535 ))
}

if [[ "$MODE" == "1" || "$MODE" == "3" ]]; then
    read -rp "TCP port [5514]: " TCP_PORT
    TCP_PORT="${TCP_PORT:-5514}"
    validate_port "$TCP_PORT" || exit 1
fi

if [[ "$MODE" == "2" || "$MODE" == "3" ]]; then
    read -rp "TLS port [6514]: " TLS_PORT
    TLS_PORT="${TLS_PORT:-6514}"
    validate_port "$TLS_PORT" || exit 1

    read -rp "Receiver hostname [$(hostname)]: " SERVER_NAME
    SERVER_NAME="${SERVER_NAME:-$(hostname)}"

    read -rp "Permitted client hostname: " CLIENT_NAME

    for NAME in "$SERVER_NAME" "$CLIENT_NAME"; do
        if [[ ! "$NAME" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]]; then
            echo "Error: Invalid hostname."
            exit 1
        fi
    done
fi

if [[ "$MODE" == "3" ]] &&
    (( 10#$TCP_PORT == 10#$TLS_PORT )); then
    echo "Error: TCP and TLS ports must differ."
    exit 1
fi

# Protect existing configuration
if [[ -f "$CONFIG_FILE" ]]; then
    read -rp "Existing configuration found. Replace it? [y/N]: " CONFIRM

    if [[ "$CONFIRM" != "y" && "$CONFIRM" != "Y" ]]; then
        echo "Setup cancelled. Existing configuration preserved."
        exit 0
    fi
fi

# Install dependencies
echo "[1/5] Installing dependencies..."

apt-get update
apt-get install -y rsyslog rsyslog-gnutls openssl

# Prepare log storage
echo "[2/5] Preparing log storage..."

install -d -o syslog -g adm -m 0750 "$LOG_DIR"

touch "$LOG_FILE"
chown syslog:adm "$LOG_FILE"
chmod 0640 "$LOG_FILE"

# Prepare TLS certificates
echo "[3/5] Preparing certificates..."

if [[ "$MODE" == "2" || "$MODE" == "3" ]]; then

    install -d -o root -g syslog -m 0750 "$CERT_DIR"

    if [[ -f "$CERT_DIR/ca.key" && -f "$CERT_DIR/ca.crt" ]]; then
        echo "Reusing existing certificate authority."

    elif [[ -e "$CERT_DIR/ca.key" || -e "$CERT_DIR/ca.crt" ]]; then
        echo "Error: Incomplete CA configuration."
        exit 1

    else
        umask 077

        openssl genrsa -out "$CERT_DIR/ca.key" 4096

        openssl req -x509 -new \
            -key "$CERT_DIR/ca.key" \
            -sha256 -days 365 \
            -out "$CERT_DIR/ca.crt" \
            -subj "/CN=SecBridge-CA" \
            -addext "basicConstraints=critical,CA:TRUE" \
            -addext "keyUsage=critical,keyCertSign,cRLSign"
    fi

    if [[ -f "$CERT_DIR/server.key" && -f "$CERT_DIR/server.crt" ]]; then
        echo "Reusing existing server certificate."

    elif [[ -e "$CERT_DIR/server.key" || -e "$CERT_DIR/server.crt" ]]; then
        echo "Error: Incomplete server certificate configuration."
        exit 1

    else
        umask 077

        openssl genrsa -out "$CERT_DIR/server.key" 2048

        openssl req -new \
            -key "$CERT_DIR/server.key" \
            -out "$CERT_DIR/server.csr" \
            -subj "/CN=$SERVER_NAME"

        cat > "$CERT_DIR/server.ext" <<EOF
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=DNS:$SERVER_NAME,IP:$RECEIVER_IP
EOF

        openssl x509 -req \
            -in "$CERT_DIR/server.csr" \
            -CA "$CERT_DIR/ca.crt" \
            -CAkey "$CERT_DIR/ca.key" \
            -CAcreateserial \
            -out "$CERT_DIR/server.crt" \
            -days 365 -sha256 \
            -extfile "$CERT_DIR/server.ext"
    fi

    chown root:root "$CERT_DIR/ca.key"
    chmod 0600 "$CERT_DIR/ca.key"

    chown root:syslog "$CERT_DIR/server.key"
    chmod 0640 "$CERT_DIR/server.key"

    chmod 0644 "$CERT_DIR/ca.crt"
    chmod 0644 "$CERT_DIR/server.crt"

    openssl verify \
        -purpose sslserver \
        -verify_hostname "$SERVER_NAME" \
        -CAfile "$CERT_DIR/ca.crt" \
        "$CERT_DIR/server.crt"

    openssl verify \
        -verify_ip "$RECEIVER_IP" \
        -CAfile "$CERT_DIR/ca.crt" \
        "$CERT_DIR/server.crt"

    if ! cmp -s \
        <(openssl pkey -in "$CERT_DIR/server.key" -pubout) \
        <(openssl x509 -in "$CERT_DIR/server.crt" -pubkey -noout); then
        echo "Error: Server certificate and private key do not match."
        exit 1
    fi

else
    echo "TLS not selected. Skipping certificates."
fi

# Back up existing configuration
echo "[4/5] Generating Rsyslog configuration..."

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

# Shared receiver configuration
cat > "$CONFIG_FILE" <<EOF
# SecBridge Remote Syslog Receiver

module(load="imtcp")

ruleset(name="secbridge_remote") {
    action(
        type="omfile"
        file="$LOG_FILE"
        template="RSYSLOG_FileFormat"
        fileOwner="syslog"
        fileGroup="adm"
        fileCreateMode="0640"
    )

    stop
}
EOF

# Standard TCP receiver
if [[ "$MODE" == "1" || "$MODE" == "3" ]]; then

    cat >> "$CONFIG_FILE" <<EOF

# Standard TCP receiver
input(
    type="imtcp"
    address="$RECEIVER_IP"
    port="$TCP_PORT"
    ruleset="secbridge_remote"
)
EOF

fi

# Encrypted TCP receiver
if [[ "$MODE" == "2" || "$MODE" == "3" ]]; then

    cat >> "$CONFIG_FILE" <<EOF

# Encrypted TCP receiver (mutual TLS)
input(
    type="imtcp"
    address="$RECEIVER_IP"
    port="$TLS_PORT"
    ruleset="secbridge_remote"

    StreamDriver.Name="gtls"
    StreamDriver.Mode="1"
    StreamDriver.AuthMode="x509/name"
    PermittedPeer="$CLIENT_NAME"

    StreamDriver.CAFile="$CERT_DIR/ca.crt"
    StreamDriver.CertFile="$CERT_DIR/server.crt"
    StreamDriver.KeyFile="$CERT_DIR/server.key"
)
EOF

fi

chmod 0644 "$CONFIG_FILE"

# Validate configuration
echo "[5/5] Validating Rsyslog configuration..."

if ! rsyslogd -N1; then
    echo "Error: Configuration validation failed."
    restore_config
    echo "Previous configuration restored."
    exit 1
fi

# Restart service
if ! systemctl restart rsyslog ||
   ! systemctl is-active --quiet rsyslog; then
    echo "Error: Rsyslog failed to start."
    restore_config
    systemctl restart rsyslog || true
    exit 1
fi

echo
echo "=================================="
echo "SecBridge receiver setup completed."
echo "=================================="
echo "Receiver IP: $RECEIVER_IP"
echo "Log file: $LOG_FILE"

if [[ "$MODE" == "1" || "$MODE" == "3" ]]; then
    echo "TCP port: $TCP_PORT"
fi

if [[ "$MODE" == "2" || "$MODE" == "3" ]]; then
    echo "TLS port: $TLS_PORT"
    echo "Permitted client: $CLIENT_NAME"
    echo "CA certificate: $CERT_DIR/ca.crt"
    echo "Client certificate enrollment is required."
fi

echo
echo "Ensure the selected ports are permitted by your firewall."
echo "Ensure the SecBridge user belongs to the adm group."
