
---
title: Scripts
layout: default
---

# Scripts

SecBridge provides automation scripts for installing
dependencies and configuring remote Syslog collection.

## Available Scripts

| Script | Purpose | Requires sudo |
| --- | --- | --- |
| `setup_ocsf.sh` | Installs Python dependencies, OCSF schema, and toolkit | No |
| `setup_rsyslog_receiver.sh` | Configures a remote Syslog receiver | Yes |
| `setup_rsyslog_sender.sh` | Configures a remote Syslog sender | Yes |
| `enroll_rsyslog_client.sh` | Signs client certificates for mutual TLS | Yes |

All scripts are located in the `scripts/` directory.

## OCSF Setup

The OCSF setup script prepares the environment
required to run SecBridge.

### Requirements

- Linux AMD64 (x86_64).
- Python 3.14 or newer.
- Git, curl, and tar.
- Internet connectivity.

### Installation

From the SecBridge project directory:

```bash
bash scripts/setup_ocsf.sh
```

The script:

1. Creates or reuses a Python virtual environment.
2. Uses uv to install Python if necessary.
3. Installs Python dependencies.
4. Downloads and compiles the OCSF schema.
5. Installs the OCSF validation toolkit.
6. Runs OCSF compliance tests.

### Installed Components

| Component | Version or Location |
| --- | --- |
| Python | 3.14 or newer |
| Virtual Environment | `.venv/` |
| Dependencies | `requirements-dev.txt` |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Compiled Schema | `ocsf/ocsf-schema-1.7.0.json` |

Activate the virtual environment after installation.

```bash
source .venv/bin/activate
```

Run the complete project test suite.

```bash
python -m pytest -v
```

The setup script can be rerun to verify or prepare
the environment again.

For additional installation and testing instructions,
see [Getting Started](getting-started.html) and
[Testing](testing.html).

---

## Remote Syslog Setup

The Rsyslog scripts allow remote Linux machines
to forward security logs to SecBridge.

Rsyslog handles network transport, while SecBridge
handles normalization, validation, storage,
and SIEM forwarding.

### Data Flow

```text
Remote Linux Machine
         |
    Rsyslog Sender
         |
    TCP or mTLS
         |
   Rsyslog Receiver
         |
 /var/log/secbridge/remote.log
         |
      SecBridge
         |
    OCSF Processing
         |
 Storage and SIEM Outputs
```

### Supported Transports

| Transport | Default Port | Encrypted |
| --- | --- | --- |
| Standard TCP | 5514/TCP | No |
| Mutual TLS (mTLS) | 6514/TCP | Yes |

Mutual TLS is the default and recommended option.

Custom ports are supported.

### Requirements

- Ubuntu or a compatible Debian-based system.
- Administrative access to both machines.
- Network connectivity between sender and receiver.
- Required firewall permissions.
- Correct system time for certificate validation.

The sender and receiver scripts install the
required Rsyslog and OpenSSL packages.

The remote sender does not require the complete
SecBridge Python environment.

---

## Receiver Setup

Run on the machine receiving remote Syslog events.

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select a transport:

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS |
| 3 | Both TCP and mutual TLS |

Option 2 is the default.

Depending on the selected transport, the script
requests the receiver IP address, listening ports,
server certificate hostname, and permitted client
hostname.

Display available IPv4 addresses:

```bash
ip -4 -br addr
```

The receiver IP address must be assigned to
the receiving machine.

### Generated Files

| File | Purpose |
| --- | --- |
| `/etc/rsyslog.d/30-secbridge-remote.conf` | Receiver configuration |
| `/etc/rsyslog.d/certs/` | TLS certificates and private keys |
| `/var/log/secbridge/remote.log` | Received Syslog events |

### Verify the Receiver

```bash
sudo rsyslogd -N1
sudo systemctl status rsyslog
sudo ss -ltnp
```

---

## Sender Setup

Run on the machine forwarding Syslog events.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select a transport:

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS |

Enter the receiver address and listening port.

When using mutual TLS, provide the server and
client certificate hostnames.

These identities must match the receiver
configuration.

### Generated Files

| File | Purpose |
| --- | --- |
| `/etc/rsyslog.d/60-secbridge-forward.conf` | Sender configuration |
| `/etc/rsyslog.d/certs/` | Client certificates and private keys |

The generated forwarding configuration uses
a LinkedList queue and unlimited retry attempts.

These retries apply to Rsyslog forwarding,
not SecBridge SIEM outputs.

Persistent disk-backed queues are not configured.

---

## Standard TCP Setup

Standard TCP does not encrypt messages or
authenticate peers using certificates.

1. Run the receiver setup script and select option 1.
2. Allow the configured TCP port through the firewall.
3. Run the sender setup script and select option 1.
4. Enter the receiver address and port.
5. Verify remote log collection.

Example receiver firewall rule:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 5514 proto tcp
```

Replace `TRUSTED_SENDER_IP` with the authorized
sender's IP address.

Use mutual TLS when forwarding sensitive logs.

---

## Mutual TLS Setup

Mutual TLS encrypts remote Syslog communication
and authenticates both the sender and receiver
using certificates.

### Certificate Specifications

| Certificate | RSA Key Size | Validity |
| --- | --- | --- |
| Certificate Authority | 4096-bit | 365 days |
| Server | 2048-bit | 365 days |
| Client | 2048-bit | 365 days |

The validity periods apply to newly generated
certificates.

### Certificate Files

Certificates are stored in:

```text
/etc/rsyslog.d/certs/
```

| File | Purpose |
| --- | --- |
| `ca.crt` | Public CA certificate |
| `ca.key` | CA private key |
| `server.crt` | Receiver certificate |
| `server.key` | Receiver private key |
| `client.csr` | Client certificate signing request |
| `client.crt` | Signed client certificate |
| `client.key` | Client private key |

### 1. Configure the Receiver

On the receiving machine:

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select option 2 and provide the receiver address,
TLS port, server hostname, and permitted client
hostname.

The script generates or verifies the CA and
server certificates.

### 2. Prepare the Sender

On the sending machine:

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select option 2 and provide the corresponding
receiver address, port, and certificate hostnames.

If a signed client certificate is unavailable,
the script generates a private key and CSR,
then exits with enrollment instructions.

### 3. Transfer the CSR

Transfer the following file to the receiver
administrator using an authorized transfer method:

```text
/etc/rsyslog.d/certs/client.csr
```

The client private key must remain on the sender.

Calculate the CSR public key fingerprint:

```bash
sudo openssl req \
  -in /etc/rsyslog.d/certs/client.csr \
  -noout -pubkey |
  openssl pkey -pubin -outform DER |
  openssl dgst -sha256
```

Provide the fingerprint to the receiver administrator
through a trusted communication channel.

### 4. Enroll the Client

On the receiving machine:

```bash
sudo bash scripts/enroll_rsyslog_client.sh
```

Provide the client hostname and transferred
CSR location.

The script verifies the CSR signature and
requested identity, displays the SHA-256 public
key fingerprint, and requests administrator approval.

Verify the fingerprint before approving enrollment.

The signed certificate is saved as:

```text
/etc/rsyslog.d/certs/CLIENT_NAME-client.crt
```

The script refuses to overwrite an existing
client certificate.

### 5. Transfer Public Certificates

Transfer the signed client certificate and
public CA certificate back to the sender.

| Receiver File | Sender Destination |
| --- | --- |
| `CLIENT_NAME-client.crt` | `/etc/rsyslog.d/certs/client.crt` |
| `ca.crt` | `/etc/rsyslog.d/certs/ca.crt` |

Verify the authenticity of the CA certificate
before trusting it.

Never transfer private keys during enrollment.

### 6. Complete Sender Setup

Run the sender script again.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select mutual TLS and provide the same
connection settings and certificate identities.

The script verifies the certificates and
configures encrypted forwarding.

### 7. Configure the Firewall

On the receiving machine:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 6514 proto tcp
```

Replace the example IP address and port
with the appropriate deployment settings.

Only modify firewall rules when authorized.

---

## Connect Remote Syslog to SecBridge

On the receiving machine, open the
SecBridge configuration.

```bash
nano config/config.yaml
```

Enable Syslog and add the remote log path
under the existing inputs section.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/secbridge/remote.log
```

Additional local Syslog files can also
be included.

Verify read access:

```bash
test -r /var/log/secbridge/remote.log && echo "Readable"
```

If additional access is required and the
file belongs to the adm group:

```bash
sudo usermod -aG adm "$USER"
```

Only grant group membership to authorized users.

Log out and log back in after changing
group membership.

Start SecBridge:

```bash
source .venv/bin/activate
python src/secbridge.py
```

For additional configuration instructions,
see [Configuration](configuration.html).

---

## Verify Remote Log Collection

On the receiving machine, monitor incoming logs:

```bash
sudo tail -n 0 -F /var/log/secbridge/remote.log
```

On the sending machine, generate a test event:

```bash
logger -t secbridge_test "SecBridge remote Syslog test"
```

Verify that the message appears in the
receiver's log file.

If SecBridge local storage is enabled,
verify normalized events:

```bash
tail -n 5 data/normalized.jsonl
```

Filter normalized Syslog events using jq:

```bash
jq -c 'select(.metadata.product.name == "Syslog")' \
  data/normalized.jsonl
```

If SIEM outputs are enabled, verify events
at the configured destinations.

See [Outputs](outputs.html) for search examples.

---

## Configuration Backup and Recovery

The sender and receiver scripts request
approval before replacing existing generated
Rsyslog configurations.

When replacement is approved, a timestamped
backup is created.

The scripts validate the new configuration
before restarting Rsyslog.

If validation or service startup fails,
the previous configuration is restored,
or the new configuration is removed if
no previous file existed.

Rollback does not automatically remove
installed packages, certificates, or log files.

---

## Certificate Management

Check certificate expiration dates using OpenSSL.

On the sender:

```bash
sudo openssl x509 \
  -in /etc/rsyslog.d/certs/client.crt \
  -noout -subject -issuer -dates
```

On the receiver:

```bash
sudo openssl x509 \
  -in /etc/rsyslog.d/certs/server.crt \
  -noout -subject -issuer -dates
```

Check the CA certificate:

```bash
sudo openssl x509 \
  -in /etc/rsyslog.d/certs/ca.crt \
  -noout -subject -issuer -dates
```

Verify the client certificate on the sender:

```bash
sudo openssl verify \
  -purpose sslclient \
  -CAfile /etc/rsyslog.d/certs/ca.crt \
  /etc/rsyslog.d/certs/client.crt
```

Automatic certificate renewal and revocation
management are not currently implemented.

Administrators must manage certificate
replacement before expiration.

---

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| OCSF setup fails | Verify Python, dependencies, architecture, and internet connectivity |
| Virtual environment is incompatible | Back up the existing environment and rerun setup |
| Rsyslog fails to start | Validate the configuration and inspect service logs |
| Receiver is not listening | Verify the configured IP address and port |
| Sender cannot connect | Check network connectivity and firewall rules |
| Certificate enrollment fails | Verify the CSR, hostname, and fingerprint |
| TLS authentication fails | Verify certificate trust, identities, and expiration |
| Remote log file is empty | Check sender and receiver configurations |
| SecBridge cannot read logs | Verify file and directory permissions |
| Normalized events are missing | Check input configuration and OCSF validation |

### Diagnostic Commands

Validate the Rsyslog configuration:

```bash
sudo rsyslogd -N1
```

Review service status and logs:

```bash
sudo systemctl status rsyslog
sudo journalctl -u rsyslog -n 50 --no-pager
```

Check listening ports and firewall rules:

```bash
sudo ss -ltnp
sudo ufw status verbose
```

Test connectivity from the sender:

```bash
nc -vz -w 5 RECEIVER_IP 6514
```

Use port 5514 for standard TCP or the
configured custom port.

A successful TCP connection does not
confirm successful TLS authentication
or log delivery.

For general troubleshooting, see
[Getting Started](getting-started.html).

---

## Security Considerations

- Review scripts before executing them.
- Use administrator privileges only when required.
- Prefer mutual TLS over standard TCP.
- Restrict network access to authorized machines.
- Verify certificate identities and fingerprints.
- Protect private keys and the certificate authority.
- Monitor certificate expiration and storage usage.
- Review which Syslog messages are being forwarded.
- Never commit credentials, private keys, or
  sensitive security logs to GitHub.

## Current Limitations

- The OCSF installer currently targets Linux AMD64.
- Rsyslog setup scripts require Debian-based Linux.
- The generated receiver configuration permits
  one configured mTLS client hostname.
- Persistent disk-backed forwarding queues
  are not configured.
- Certificate enrollment and renewal require
  manual administration.
- Remote log rotation and retention are not
  configured by the scripts.
- Configuration rollback does not reverse
  every system modification.

See [Development](development.html) for
planned improvements.

## Additional Resources

- [Rsyslog Documentation](https://www.rsyslog.com/doc/)
- [OpenSSL Documentation](https://docs.openssl.org/)
- [Python Virtual Environments](https://docs.python.org/3/library/venv.html)
- [uv Documentation](https://docs.astral.sh/uv/)
- [OCSF Toolkit](https://github.com/ocsf/ocsf-toolkit)
