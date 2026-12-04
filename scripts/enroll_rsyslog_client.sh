#!/usr/bin/env bash

set -euo pipefail
umask 077

CERT_DIR="/etc/rsyslog.d/certs"
CA_CERT="$CERT_DIR/ca.crt"
CA_KEY="$CERT_DIR/ca.key"

echo "=================================="
echo "SecBridge Rsyslog Client Enrollment"
echo "=================================="

# Check administrator privileges
if [[ "$(id -u)" -ne 0 ]]; then
    echo "Please run this script using sudo."
    exit 1
fi

# Check dependencies
if ! command -v openssl >/dev/null 2>&1; then
    echo "Error: OpenSSL is not installed."
    exit 1
fi

# Check certificate authority
if [[ ! -f "$CA_CERT" || ! -f "$CA_KEY" ]]; then
    echo "Error: Certificate authority not found."
    echo "Run setup_rsyslog_receiver.sh first."
    exit 1
fi

# Collect client information
read -rp "Client hostname: " CLIENT_NAME

if [[ ! "$CLIENT_NAME" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]]; then
    echo "Error: Invalid client hostname."
    exit 1
fi

read -rp "Path to client CSR: " CSR_PATH

if [[ ! -f "$CSR_PATH" ]]; then
    echo "Error: CSR file not found."
    exit 1
fi

OUTPUT_CERT="$CERT_DIR/$CLIENT_NAME-client.crt"

# Protect existing certificates
if [[ -e "$OUTPUT_CERT" ]]; then
    echo "Error: Client certificate already exists."
    echo "$OUTPUT_CERT"
    echo "Existing certificate has been preserved."
    exit 1
fi

# Create temporary working directory
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT

cp -- "$CSR_PATH" "$WORK_DIR/client.csr"

# Validate certificate request
echo "[1/4] Validating client CSR..."

openssl req \
    -in "$WORK_DIR/client.csr" \
    -noout -verify

CSR_SUBJECT="$(openssl req \
    -in "$WORK_DIR/client.csr" \
    -noout -subject \
    -nameopt RFC2253)"

if [[ "$CSR_SUBJECT" != "subject=CN=$CLIENT_NAME" ]]; then
    echo "Error: CSR identity does not match client hostname."
    echo "$CSR_SUBJECT"
    exit 1
fi

echo
echo "Requested client: $CLIENT_NAME"
echo "$CSR_SUBJECT"

echo "Public key fingerprint (SHA-256):"

openssl req \
    -in "$WORK_DIR/client.csr" \
    -noout -pubkey |
    openssl pkey -pubin -outform DER |
    openssl dgst -sha256

echo
echo "Verify the client's identity and fingerprint"
echo "through a trusted channel before approving."

read -rp "Approve this client certificate? [y/N]: " CONFIRM

if [[ "$CONFIRM" != "y" && "$CONFIRM" != "Y" ]]; then
    echo "Enrollment cancelled."
    exit 0
fi

# Prepare certificate extensions
echo "[2/4] Preparing certificate extensions..."

cat > "$WORK_DIR/client.ext" <<EOF
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=clientAuth
subjectAltName=DNS:$CLIENT_NAME
EOF

# Sign client certificate
echo "[3/4] Signing client certificate..."

openssl x509 -req \
    -in "$WORK_DIR/client.csr" \
    -CA "$CA_CERT" \
    -CAkey "$CA_KEY" \
    -set_serial "0x$(openssl rand -hex 16)" \
    -out "$WORK_DIR/client.crt" \
    -days 365 \
    -sha256 \
    -extfile "$WORK_DIR/client.ext"

# Verify signed certificate
echo "[4/4] Verifying client certificate..."

openssl verify \
    -purpose sslclient \
    -verify_hostname "$CLIENT_NAME" \
    -CAfile "$CA_CERT" \
    "$WORK_DIR/client.crt"

# Install without replacing existing certificates
if ! (set -o noclobber; cat "$WORK_DIR/client.crt" > "$OUTPUT_CERT"); then
    echo "Error: Could not safely create client certificate."
    exit 1
fi

chown root:root "$OUTPUT_CERT"
chmod 0644 "$OUTPUT_CERT"

echo
echo "=================================="
echo "Client enrollment completed."
echo "=================================="
echo "Client: $CLIENT_NAME"
echo "Certificate: $OUTPUT_CERT"
echo "CA certificate: $CA_CERT"

echo
echo "Transfer the signed client certificate"
echo "and public CA certificate to the client."

echo
echo "Client certificate destination:"
echo "/etc/rsyslog.d/certs/client.crt"

echo
echo "CA certificate destination:"
echo "/etc/rsyslog.d/certs/ca.crt"

echo
echo "Ensure the receiver permits this client hostname."
echo "Run the sender setup script again after installation."

echo
echo "Never transfer the CA or client private keys."
