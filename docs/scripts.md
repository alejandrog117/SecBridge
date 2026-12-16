---
title: Scripts
layout: default
---

# Scripts

SecBridge provides automation scripts for preparing
the application environment and configuring remote
Syslog collection.

## Available Scripts

| Script | Purpose | Requires sudo |
| --- | --- | --- |
| `setup_ocsf.sh` | Installs Python dependencies, OCSF schema, and toolkit | No |
| `setup_rsyslog_receiver.sh` | Configures a remote Syslog receiver | Yes |
| `setup_rsyslog_sender.sh` | Configures a remote Syslog sender | Yes |
| `enroll_rsyslog_client.sh` | Signs client certificates for mutual TLS | Yes |

All scripts are located in the `scripts/` directory.

## OCSF Setup

### Requirements

- Linux AMD64 (x86_64).
- Git, curl, and tar.
- Internet connectivity.

The setup script uses uv to install Python if necessary.

### Usage

From the SecBridge project directory:

```bash
bash scripts/setup_ocsf.sh
```

The script:

1. Creates or reuses a Python virtual environment.
2. Prepares Python and installs dependencies.
3. Downloads and compiles the OCSF schema.
4. Installs the OCSF validation toolkit.
5. Runs OCSF compliance tests.

### Installed Components

| Component | Version or Location |
| --- | --- |
| Python | 3.14 or newer |
| Virtual Environment | `.venv/` |
| Dependencies | `requirements-dev.txt` |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Compiled Schema | `ocsf/ocsf-schema-1.7.0.json` |

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the complete test suite:

```bash
python -m pytest -v
```

The setup script can be rerun to prepare or verify
the environment.

See [Getting Started](getting-started.html) and
[Testing](testing.html) for additional instructions.

## Remote Syslog Setup

The Rsyslog scripts allow remote Linux machines
to forward security logs to SecBridge.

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
- Correct system time for certificate validation.

The setup scripts install the required Rsyslog
and OpenSSL packages.

The remote sender does not require the complete
SecBridge Python environment.

## Receiver Script

Run on the receiving machine:

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select a transport:

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS (default) |
| 3 | Both TCP and mutual TLS |

Depending on the selected transport, provide:

- Receiver IP address.
- Listening port or ports.
- Server certificate hostname.
- Permitted client certificate hostname.

Display available IPv4 addresses:

```bash
ip -4 -br addr
```

The receiver IP address must be assigned to
the receiving machine.

### Generated Files

| Location | Purpose |
| --- | --- |
| `/etc/rsyslog.d/30-secbridge-remote.conf` | Receiver configuration |
| `/etc/rsyslog.d/certs/` | Certificates and private keys |
| `/var/log/secbridge/remote.log` | Received Syslog events |

Verify the receiver:

```bash
sudo rsyslogd -N1
sudo systemctl status rsyslog
sudo ss -ltnp
```

## Sender Script

Run on the sending machine:

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select a transport:

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS |

Provide the receiver address and listening port.

For mutual TLS, provide the server and client
certificate hostnames matching the receiver
configuration.

### Generated Files

| Location | Purpose |
| --- | --- |
| `/etc/rsyslog.d/60-secbridge-forward.conf` | Sender configuration |
| `/etc/rsyslog.d/certs/` | Client certificates and private keys |

The generated Rsyslog forwarding configuration
uses a LinkedList queue and unlimited retry attempts.

These retries apply to Rsyslog forwarding,
not SecBridge SIEM outputs.

Persistent disk-backed queues are not configured.

## Standard TCP Setup

Standard TCP does not encrypt messages or
authenticate peers using certificates.

1. Run the receiver script and select option 1.
2. Enter the receiver address and listening port.
3. Run the sender script and select option 1.
4. Enter the corresponding receiver address and port.
5. Verify remote log collection.

Ensure the configured port is accessible between
authorized sender and receiver machines.

Use mutual TLS when forwarding sensitive logs.

## Mutual TLS Setup

Mutual TLS encrypts remote Syslog communication
and authenticates both machines using certificates.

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
connection settings and certificate identities.

If a signed client certificate is unavailable,
the script generates a private key and certificate
signing request (CSR), then exits with enrollment
instructions.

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

The script verifies the CSR signature and requested
identity, displays the public key fingerprint,
and requests administrator approval.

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

Run the sender script again:

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select mutual TLS and provide the same connection
settings and certificate identities.

The script verifies the certificates and
configures encrypted forwarding.

## Certificate Management

Newly generated certificates use the following
settings:

| Certificate | RSA Key Size | Validity |
| --- | --- | --- |
| Certificate Authority | 4096-bit | 365 days |
| Server | 2048-bit | 365 days |
| Client | 2048-bit | 365 days |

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

Check client certificate expiration:

```bash
sudo openssl x509 \
  -in /etc/rsyslog.d/certs/client.crt \
  -noout -subject -issuer -dates
```

Use the corresponding certificate path to check
the server or CA certificate.

Verify the client certificate:

```bash
sudo openssl verify \
  -purpose sslclient \
  -CAfile /etc/rsyslog.d/certs/ca.crt \
  /etc/rsyslog.d/certs/client.crt
```

Automatic certificate renewal and revocation
management are not implemented.

Administrators must manage certificate replacement
before expiration.

## Connect Remote Syslog to SecBridge

On the receiving machine, update
`config/config.yaml`:

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/secbridge/remote.log
```

Preserve the remaining configuration sections.

Additional local Syslog files can also be included.

Verify that the SecBridge user can read the file:

```bash
test -r /var/log/secbridge/remote.log && echo "Readable"
```

Start SecBridge:

```bash
source .venv/bin/activate
python src/secbridge.py
```

See [Configuration](configuration.html) for
additional settings.

## Verify Remote Log Collection

On the receiving machine, monitor incoming logs:

```bash
sudo tail -n 0 -F /var/log/secbridge/remote.log
```

On the sending machine, generate a test event:

```bash
logger -t secbridge_test "SecBridge remote Syslog test"
```

Verify that the message appears in the receiver's
log file.

If local storage is enabled, inspect normalized events:

```bash
tail -n 5 data/normalized.jsonl
```

If SIEM outputs are enabled, verify events at
the configured destinations.

See [Outputs](outputs.html) for destination-specific
verification instructions.

## Configuration Backup and Recovery

The sender and receiver scripts request approval
before replacing existing generated configurations.

When replacement is approved, a timestamped
backup is created.

The scripts validate the new configuration
before restarting Rsyslog.

If validation or service startup fails, the
previous configuration is restored, or the
new configuration is removed if no previous
file existed.

Rollback does not automatically remove installed
packages, certificates, or log files.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| OCSF setup fails | Verify dependencies, architecture, and internet connectivity |
| Rsyslog fails to start | Validate configuration and inspect service logs |
| Receiver is not listening | Verify the configured address and port |
| Sender cannot connect | Verify network connectivity |
| Certificate enrollment fails | Verify the CSR, hostname, and fingerprint |
| TLS authentication fails | Verify certificate trust, identities, and expiration |
| Remote log file is empty | Check sender and receiver configurations |
| SecBridge cannot read logs | Verify file and directory access |
| Normalized events are missing | Check input settings and OCSF validation |

### Diagnostic Commands

Validate the Rsyslog configuration:

```bash
sudo rsyslogd -N1
```

Inspect service status and logs:

```bash
sudo systemctl status rsyslog
sudo journalctl -u rsyslog -n 50 --no-pager
```

Check listening ports:

```bash
sudo ss -ltnp
```

Test connectivity from the sender:

```bash
nc -vz -w 5 RECEIVER_IP 6514
```

Replace the receiver address and port as needed.

A successful TCP connection does not confirm
successful TLS authentication or log delivery.

## Security and Limitations

- Prefer mutual TLS over standard TCP.
- Verify certificate identities and fingerprints.
- Protect private keys and CA credentials.
- Never commit credentials or sensitive logs.
- The OCSF installer targets Linux AMD64.
- Rsyslog setup scripts require Debian-based Linux.
- The receiver permits one configured mTLS client hostname.
- Persistent disk-backed forwarding queues are not configured.
- Certificate renewal requires manual administration.
- Remote log rotation and retention are not configured.
- Configuration rollback does not reverse every system modification.

See [Development](development.html) for planned
improvements.

## Related Documentation

- [Getting Started](getting-started.html)
- [Inputs](inputs.html)
- [Configuration](configuration.html)
- [Architecture](architecture.html)
- [Testing](testing.html)

## Additional Resources

- [Rsyslog Documentation](https://www.rsyslog.com/doc/)
- [OpenSSL Documentation](https://docs.openssl.org/)
- [uv Documentation](https://docs.astral.sh/uv/)
- [OCSF Toolkit](https://github.com/ocsf/ocsf-toolkit)
