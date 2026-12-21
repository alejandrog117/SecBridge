---
title: Scripts
layout: default
---

# Scripts

SecBridge includes scripts for OCSF setup,
remote Syslog configuration, certificate enrollment,
and integration testing.

Run commands from the SecBridge project root.

## Setup Scripts

| Script | Purpose |
| --- | --- |
| `scripts/setup_ocsf.sh` | Prepare dependencies and OCSF validation |
| `scripts/setup_rsyslog_receiver.sh` | Configure remote Syslog collection |
| `scripts/setup_rsyslog_sender.sh` | Configure Syslog forwarding |
| `scripts/enroll_rsyslog_client.sh` | Enroll mutual TLS clients |

## OCSF Setup

```bash
bash scripts/setup_ocsf.sh
```

The setup script targets Linux AMD64 and requires
Git, curl, tar, and internet connectivity.

The script performs the following operations.

1. Creates or reuses the Python virtual environment.
2. Installs required dependencies.
3. Downloads and compiles the OCSF schema.
4. Installs the validation toolkit.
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

Activate the environment after setup.

```bash
source .venv/bin/activate
```

## Remote Syslog Setup

Remote Syslog collection uses Rsyslog to receive
events from other machines.

SecBridge monitors the resulting log file.

The setup scripts require a Debian-based Linux
system and administrative privileges.

### Supported Transports

| Transport | Default Port | Encryption |
| --- | --- | --- |
| TCP | 5514 | No |
| Mutual TLS | 6514 | Yes |

Mutual TLS is recommended for authenticated,
encrypted forwarding.

## Configure the Receiver

Run on the receiving machine.

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select the desired transport.

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS |
| 3 | Both TCP and mutual TLS |

Provide the receiver IP address, listening ports,
and certificate identities when requested.

The receiver IP must be assigned to the receiving
machine.

### Receiver Files

| Location | Purpose |
| --- | --- |
| `/etc/rsyslog.d/30-secbridge-remote.conf` | Receiver configuration |
| `/etc/rsyslog.d/certs/` | Certificates and private keys |
| `/var/log/secbridge/remote.log` | Received Syslog events |

## Configure the Sender

Run on the sending machine.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

| Option | Transport |
| --- | --- |
| 1 | Standard TCP |
| 2 | Mutual TLS |

Provide the receiver address and listening port.

For mutual TLS, use the certificate identities
configured on the receiver.

### Sender Files

| Location | Purpose |
| --- | --- |
| `/etc/rsyslog.d/60-secbridge-forward.conf` | Forwarding configuration |
| `/etc/rsyslog.d/certs/` | Client certificates and private keys |

The sender configuration uses an Rsyslog LinkedList
queue with unlimited retry attempts.

These retries apply only to Rsyslog forwarding.

## Mutual TLS Certificate Enrollment

Complete the following steps when configuring
a new mutual TLS sender.

### 1. Generate the Certificate Request

Run the sender setup script and select mutual TLS.

If a signed client certificate is unavailable,
the script generates a private key and certificate
signing request (CSR).

```text
/etc/rsyslog.d/certs/client.csr
```

### 2. Verify the CSR Fingerprint

On the sender, calculate the public key fingerprint.

```bash
sudo openssl req \
  -in /etc/rsyslog.d/certs/client.csr \
  -noout -pubkey |
  openssl pkey -pubin -outform DER |
  openssl dgst -sha256
```

Transfer the CSR to the receiver administrator
using an authorized transfer method.

Communicate the fingerprint through a trusted
independent channel.

The client private key must remain on the sender.

### 3. Enroll the Client

Run on the receiving machine.

```bash
sudo bash scripts/enroll_rsyslog_client.sh
```

Provide the client hostname and transferred CSR path.

Verify the requested identity and displayed fingerprint
before approving enrollment.

The signed certificate is saved under:

```text
/etc/rsyslog.d/certs/CLIENT_NAME-client.crt
```

### 4. Transfer Public Certificates

Transfer the following public certificates to
the sending machine.

| Receiver File | Sender Destination |
| --- | --- |
| `CLIENT_NAME-client.crt` | `/etc/rsyslog.d/certs/client.crt` |
| `ca.crt` | `/etc/rsyslog.d/certs/ca.crt` |

Verify the authenticity of the CA certificate
before trusting it.

Never transfer private keys during enrollment.

### 5. Complete Sender Configuration

Run the sender script again.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select mutual TLS and provide the same connection
settings and certificate identities.

## Enable Remote Collection in SecBridge

Add the receiver's log file to the Syslog input
in `config/config.yaml`.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      - /var/log/secbridge/remote.log
```

Remote Syslog events use the same normalization
and routing pipeline as local Syslog events.

## Verify Remote Collection

Monitor the received log file on the receiver.

```bash
sudo tail -n 0 -F /var/log/secbridge/remote.log
```

Generate a test event on the sender.

```bash
logger -t secbridge_test "Remote Syslog verification"
```

Confirm that the event appears on the receiver
and is processed by SecBridge.

## Configuration Backup and Recovery

The sender and receiver scripts request approval
before replacing existing generated configurations.

Approved replacements create timestamped backups.

The scripts validate the configuration before
restarting Rsyslog and attempt to restore the
previous configuration if validation or startup fails.

Rollback does not remove installed packages,
certificates, or collected logs.

## Integration Scripts

Integration scripts are located in `tests/integration/`.

| Script | Purpose |
| --- | --- |
| `common.sh` | Shared testing functions |
| `test_splunk.sh` | Live Splunk integration |
| `test_wazuh.sh` | Live Wazuh integration |
| `test_graylog.sh` | Live Graylog integration |
| `test_routing.sh` | Simulated routing scenarios |
| `test_multisource_routing.sh` | Multi-source routing verification |
| `test_live_splunk_routing.sh` | Live Splunk routing verification |

See [Testing](testing.html) for execution instructions,
requirements, and verified results.

## Diagnostics

Validate the Rsyslog configuration.

```bash
sudo rsyslogd -N1
```

Check service status and recent errors.

```bash
sudo systemctl status rsyslog
sudo journalctl -u rsyslog -n 50 --no-pager
```

Verify configured listening ports.

```bash
sudo ss -ltnp
```

## Current Limitations

- The OCSF installer targets Linux AMD64.
- Rsyslog setup scripts require Debian-based Linux.
- The receiver permits one configured mutual TLS client hostname.
- Certificate renewal requires manual administration.
- Persistent disk-backed forwarding queues are not configured.
- Remote log rotation and retention require separate configuration.

## Related Documentation

- [Getting Started](getting-started.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Routing](routing.html)
- [Testing](testing.html)
