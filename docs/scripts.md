
---
title: Scripts
layout: default
---

# Scripts

SecBridge provides automation scripts to simplify
installation, dependency management, and remote
Syslog configuration.

## Available Scripts

| Script | Purpose |
| --- | --- |
| `setup_ocsf.sh` | Installs Python dependencies, OCSF schema, and validation toolkit |
| `setup_rsyslog_receiver.sh` | Configures a remote Syslog receiver |
| `setup_rsyslog_sender.sh` | Configures a remote Syslog sender |
| `enroll_rsyslog_client.sh` | Signs client certificates for mutual TLS authentication |

All scripts are located in the scripts directory.

---

## OCSF Setup Script

### setup_ocsf.sh

This script prepares the environment required
to run SecBridge.

It performs the following tasks:

- Checks Python compatibility.
- Creates a Python virtual environment.
- Installs required Python dependencies.
- Downloads the OCSF 1.7.0 schema.
- Compiles the OCSF schema.
- Installs the OCSF validation toolkit.
- Runs OCSF compliance tests.

For installation instructions, see
[Getting Started](getting-started.html).

---

## Remote Syslog Setup

The Rsyslog setup scripts allow remote machines
to forward system and authentication logs to
a machine running SecBridge.

The scripts are designed for Ubuntu and compatible
Debian-based Linux distributions.

Administrative privileges are required because
the scripts install packages and modify system
configuration files.

### Supported Transport Methods

| Transport | Default Port | Encrypted | Authentication |
| --- | --- | --- | --- |
| TCP | 5514 | No | No certificate authentication |
| Mutual TLS | 6514 | Yes | Client and server certificates |

Mutual TLS is recommended when forwarding
security logs between machines.

### Requirements

- A receiving machine running SecBridge.
- A remote machine generating Syslog events.
- Network connectivity between both machines.
- Administrative access to both machines.
- Required firewall permissions.
- SecBridge setup scripts on the appropriate machines.

---

## Receiver Setup Script

### setup_rsyslog_receiver.sh

This script configures Rsyslog to receive logs
from remote machines.

Run the following command on the receiving machine
from the SecBridge project directory.

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Follow the interactive prompts to configure:

- Transport method.
- Listening address.
- Server hostname.
- Authorized client hostname for mutual TLS.

The script installs required packages and creates
the necessary Rsyslog configuration.

When mutual TLS is selected, it also creates
the certificate authority and server certificates.

### Receiver Files

| File or Directory | Purpose |
| --- | --- |
| `/etc/rsyslog.d/30-secbridge-remote.conf` | Receiver configuration |
| `/etc/rsyslog.d/certs/` | TLS certificates and keys |
| `/var/log/secbridge/remote.log` | Received Syslog events |

The script validates the Rsyslog configuration
before restarting the service.

Verify that Rsyslog is running.

```bash
sudo systemctl status rsyslog
```

Verify listening ports.

```bash
sudo ss -tlnp
```

---

## Sender Setup Script

### setup_rsyslog_sender.sh

This script configures a remote machine to forward
Syslog events to the receiver.

Run the following command on the sending machine.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Follow the interactive prompts to configure:

- Transport method.
- Receiver hostname or IP address.
- Server certificate hostname when using mutual TLS.
- Client hostname when using mutual TLS.

The script creates the forwarding configuration
and validates the Rsyslog settings.

### Sender Files

| File or Directory | Purpose |
| --- | --- |
| `/etc/rsyslog.d/60-secbridge-forward.conf` | Sender configuration |
| `/etc/rsyslog.d/certs/` | Client certificates and keys |

When standard TCP is selected, certificate
enrollment is not required.

When mutual TLS is selected, the sender generates
a private key and certificate signing request.

Certificate enrollment must be completed before
encrypted forwarding can begin.

---

## Standard TCP Setup

Use this procedure when encryption is not required
in an authorized testing environment.

### 1. Configure the Receiver

On the receiving machine:

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select standard TCP.

### 2. Configure the Sender

On the sending machine:

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select standard TCP and enter the receiver's
hostname or IP address.

### 3. Configure the Firewall

On the receiving machine:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 5514 proto tcp
```

Replace TRUSTED_SENDER_IP with the authorized
sender's IP address.

### 4. Verify Forwarding

On the sending machine:

```bash
logger -t secbridge_test "Remote TCP Syslog test"
```

On the receiving machine:

```bash
sudo tail -f /var/log/secbridge/remote.log
```

Standard TCP does not encrypt transmitted logs.

---

## Mutual TLS Setup

Mutual TLS provides encrypted communication
and certificate-based authentication between
the sender and receiver.

Both machines must have valid certificates
signed by a trusted certificate authority.

### 1. Configure the Receiver

On the receiving machine:

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Select mutual TLS and provide the requested
server and client information.

The script generates the certificate authority,
server certificate, and server private key.

### 2. Configure the Sender

On the sending machine:

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select mutual TLS and provide the requested
receiver and client information.

The sender generates the following files:

| File | Purpose |
| --- | --- |
| `client.key` | Client private key |
| `client.csr` | Certificate signing request |

These files are located in:

```text
/etc/rsyslog.d/certs/
```

The sender setup pauses until the signed client
certificate and CA certificate are available.

### 3. Transfer the Certificate Signing Request

Transfer the following file from the sender
to the receiver administrator using an authorized
and secure transfer method.

```text
/etc/rsyslog.d/certs/client.csr
```

Only transfer the certificate signing request.

The client private key must remain on the
sending machine.

### 4. Enroll the Client Certificate

On the receiving machine, run:

```bash
sudo bash scripts/enroll_rsyslog_client.sh
```

Follow the prompts to provide:

- Client hostname.
- Location of the certificate signing request.

The script verifies the request and displays
its certificate request fingerprint.

Verify the fingerprint with the sender through
a trusted communication channel before approving
the certificate.

The client hostname must match the identity
configured on the receiver.

The signed certificate is created in:

```text
/etc/rsyslog.d/certs/
```

The generated filename follows this format:

```text
CLIENT_NAME-client.crt
```

Replace CLIENT_NAME with the enrolled client hostname.

### 5. Transfer the Certificates

Transfer the following public certificates
from the receiver to the sending machine.

| Certificate | Purpose |
| --- | --- |
| Signed client certificate | Authenticates the sender |
| CA certificate | Establishes trust in the receiver |

On the sending machine, place the certificates
at the following locations:

```text
/etc/rsyslog.d/certs/client.crt
/etc/rsyslog.d/certs/ca.crt
```

The signed client certificate must be renamed
to client.crt on the sending machine.

Never transfer the CA private key, server private
key, or client private key.

### 6. Complete the Sender Setup

On the sending machine, run the sender setup
script again.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

Select mutual TLS and use the same receiver
and client information.

The script checks the certificates and completes
the forwarding configuration.

### 7. Configure the Firewall

On the receiving machine:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 6514 proto tcp
```

Replace TRUSTED_SENDER_IP with the authorized
sender's IP address.

Verify the firewall configuration.

```bash
sudo ufw status numbered
```

### 8. Verify Encrypted Forwarding

On the sending machine:

```bash
logger -t secbridge_test "Remote mTLS Syslog test"
```

On the receiving machine:

```bash
sudo tail -f /var/log/secbridge/remote.log
```

Verify that the generated message appears
in the receiver's log file.

---

## Connect Remote Syslog to SecBridge

After configuring either TCP or mutual TLS,
enable the remote Syslog input.

Open the SecBridge configuration file.

```bash
nano config/config.yaml
```

Under the inputs section, configure:

```yaml
syslog:
  enabled: true
  paths:
    - /var/log/secbridge/remote.log
```

Additional local Syslog paths can be included
if needed.

Verify that the user running SecBridge can
read the remote log file.

```bash
test -r /var/log/secbridge/remote.log && echo "Readable"
```

If the file belongs to the adm group and
additional permissions are required:

```bash
sudo usermod -aG adm "$USER"
```

Log out and log back in after changing
group membership.

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate another test message on the sender.

```bash
logger -t secbridge_test "SecBridge remote input verification"
```

If local storage is enabled, verify that
SecBridge produces normalized events.

```bash
tail -f data/normalized.jsonl
```

Events are also forwarded to any enabled
SIEM outputs after passing OCSF validation.

---

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Rsyslog fails to start | Validate the configuration and inspect service logs |
| Receiver is not listening | Check the configured address, port, and transport |
| Sender cannot connect | Check network connectivity and firewall rules |
| Certificate enrollment fails | Verify the CSR and client hostname |
| TLS authentication fails | Verify certificates, hostnames, and CA trust |
| Certificate and key mismatch | Verify that the signed certificate belongs to the sender |
| Remote log file is empty | Check sender and receiver configuration |
| SecBridge cannot read remote logs | Verify file permissions and group membership |
| Remote logs are not normalized | Check the Syslog input configuration and event format |

### Validate Rsyslog Configuration

```bash
sudo rsyslogd -N1
```

### Check Service Status

```bash
sudo systemctl status rsyslog
```

### View Service Logs

```bash
sudo journalctl -u rsyslog -n 50 --no-pager
```

### Check Listening Ports

```bash
sudo ss -tlnp
```

### Check Firewall Rules

```bash
sudo ufw status verbose
```

### Test TCP Connectivity

For standard TCP:

```bash
nc -vz -w 5 RECEIVER_IP 5514
```

For mutual TLS:

```bash
nc -vz -w 5 RECEIVER_IP 6514
```

Replace RECEIVER_IP with the actual receiver
address.

A successful TCP connection does not guarantee
successful TLS authentication.

### Check Certificate Information

On the sending machine:

```bash
sudo openssl x509 \
  -in /etc/rsyslog.d/certs/client.crt \
  -noout -subject -issuer -dates
```

Verify the client certificate against the CA.

```bash
sudo openssl verify \
  -purpose sslclient \
  -CAfile /etc/rsyslog.d/certs/ca.crt \
  /etc/rsyslog.d/certs/client.crt
```

For additional troubleshooting, see
[Getting Started](getting-started.html).

---

## Security Considerations

- Prefer mutual TLS for remote log forwarding.
- Restrict firewall rules to authorized machines.
- Verify certificate request fingerprints.
- Keep private keys on their original machines.
- Protect certificate and log file permissions.
- Monitor certificate expiration dates.
- Do not commit certificates containing private keys
  or authentication credentials to GitHub.
- Do not disable certificate verification to resolve
  authentication errors.

Automatic certificate renewal and revocation
management are not currently implemented.

## Additional Resources

- [Rsyslog Documentation](https://www.rsyslog.com/doc/)
- [OpenSSL Documentation](https://docs.openssl.org/)
- [Inputs](inputs.html)
- [Configuration](configuration.html)
