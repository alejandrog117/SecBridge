
---
title: Inputs
layout: default
---

# Inputs

SecBridge collects security logs from Suricata, Zeek, and Syslog.
Each input can be enabled independently, and multiple inputs can
operate simultaneously.

## Supported Inputs

| Input | Event Type | Format | OCSF Class | Class UID |
| --- | --- | --- | --- | --- |
| Suricata | Flow | JSON | Network Activity | 4001 |
| Suricata | Alert | JSON | Detection Finding | 2004 |
| Suricata | DNS | JSON | DNS Activity | 4003 |
| Zeek | Connection | JSON | Network Activity | 4001 |
| Zeek | DNS | JSON | DNS Activity | 4003 |
| Zeek | HTTP | JSON | HTTP Activity | 4002 |
| Syslog | Authentication | Text | Authentication | 3002 |
| Syslog | Sudo | Text | Base Event | 0 |
| Syslog | System | Text | Base Event | 0 |

SecBridge currently supports nine event mappings across
three security log sources.

## Prerequisites

Complete the installation instructions in
[Getting Started](getting-started.html).

Run SecBridge commands from the project directory with
the virtual environment activated:

```bash
source .venv/bin/activate
```

Create a local configuration file if one does not already exist:

```bash
cp -n config/config.example.yaml config/config.yaml
```

Only enable inputs that are installed and configured.
See [Configuration](configuration.html) for additional details.

---

## Suricata

Suricata is a network intrusion detection, intrusion prevention,
and monitoring tool. SecBridge collects supported events from
its EVE JSON log file.

### 1. Installation

On Ubuntu:

```bash
sudo apt update
sudo apt install -y suricata
suricata --version
```

### 2. Configure Suricata

Open the configuration file:

```bash
sudo nano /etc/suricata/suricata.yaml
```

Verify that the existing EVE JSON configuration includes
the following settings:

```yaml
outputs:
  - eve-log:
      enabled: yes
      filetype: regular
      filename: eve.json
      types:
        - alert
        - flow
        - dns
```

This is a simplified example. Modify the existing configuration
rather than replacing the entire outputs section.
Additional event types can remain enabled.

Identify the network interface:

```bash
ip -br addr
```

For installations using AF_PACKET, configure the appropriate
interface in the existing `af-packet` section:

```yaml
af-packet:
  - interface: YOUR_INTERFACE
```

Replace `YOUR_INTERFACE` with the actual interface name.
Preserve other capture settings.

Install or update detection rules and validate the configuration:

```bash
sudo suricata-update
sudo suricata -T -c /etc/suricata/suricata.yaml
```

Resolve configuration errors before starting the service.

### 3. Start Suricata

```bash
sudo systemctl enable --now suricata
sudo systemctl restart suricata
sudo systemctl status suricata
```

The default log file is:

```text
/var/log/suricata/eve.json
```

### 4. File Permissions

Check the log file ownership:

```bash
ls -l /var/log/suricata/eve.json
```

If the file belongs to the `suricata` group and access
is authorized:

```bash
sudo usermod -aG suricata "$USER"
```

Log out and log back in after changing group membership.

Verify read access:

```bash
test -r /var/log/suricata/eve.json && echo "Readable"
```

### 5. SecBridge Configuration

Open `config/config.yaml` and configure the Suricata input:

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json
```

Preserve other configuration sections.

### 6. Generate and Verify Events

Start SecBridge using the instructions in
[Running and Verifying Inputs](#running-and-verifying-inputs).

Install test utilities if necessary:

```bash
sudo apt install -y dnsutils curl
```

| Event | Test Command | Class UID |
| --- | --- | --- |
| DNS | `dig example.com` | 4003 |
| Flow | `curl https://example.com` | 4001 |
| Alert | Activity matching an installed detection rule | 2004 |

Monitor raw Suricata events:

```bash
tail -n 0 -F /var/log/suricata/eve.json
```

Monitor alerts specifically:

```bash
tail -n 0 -F /var/log/suricata/eve.json | grep --line-buffered '"event_type":"alert"'
```

Alert generation depends on installed detection rules.
Normal activity, including DHCP traffic, may trigger alerts
depending on the rules and network configuration.

DNS queries and HTTP requests do not necessarily generate alerts.
Flow records may appear after connections close or expire.

For additional information, see
[Suricata Documentation](https://docs.suricata.io/).

---

## Zeek

Zeek is a network security monitoring tool that generates
detailed logs about network activity.

SecBridge supports the following JSON-formatted log files:

| Log File | Class UID |
| --- | --- |
| `conn.log` | 4001 |
| `dns.log` | 4003 |
| `http.log` | 4002 |

### 1. Installation

Follow the official
[Zeek Installation Documentation](https://docs.zeek.org/en/current/install.html)
for your operating system and architecture.

Check system information:

```bash
cat /etc/os-release
uname -m
```

The following examples assume Zeek is installed under
`/opt/zeek` and managed using ZeekControl.

Verify the installation:

```bash
/opt/zeek/bin/zeek --version
```

Adjust the paths if Zeek is installed elsewhere.

### 2. Configure the Network Interface

Identify available interfaces:

```bash
ip -br addr
```

Open the Zeek node configuration:

```bash
sudo nano /opt/zeek/etc/node.cfg
```

Modify the existing standalone node:

```ini
[zeek]
type=standalone
host=localhost
interface=YOUR_INTERFACE
```

Replace `YOUR_INTERFACE` with the actual interface name.

### 3. Enable JSON Logging

Open the local Zeek policy file:

```bash
sudo nano /opt/zeek/share/zeek/site/local.zeek
```

Add the following line if it is not already present:

```text
@load policy/tuning/json-logs
```

SecBridge requires JSON-formatted Zeek logs.
The default tab-separated format is not supported.

### 4. Start Zeek

Check and deploy the configuration:

```bash
sudo /opt/zeek/bin/zeekctl check
sudo /opt/zeek/bin/zeekctl deploy
sudo /opt/zeek/bin/zeekctl status
```

Resolve configuration errors before deployment.

### 5. File Permissions

Inspect the log directory:

```bash
ls -l /opt/zeek/logs/current/
```

If the installation uses the `zeek` group and access
is authorized:

```bash
sudo usermod -aG zeek "$USER"
```

Log out and log back in after changing group membership.

Verify read access and JSON formatting:

```bash
test -r /opt/zeek/logs/current/conn.log && echo "Readable"
head -n 1 /opt/zeek/logs/current/conn.log
```

Some log files may not exist until the corresponding
network activity is observed.

### 6. SecBridge Configuration

Configure the Zeek input in `config/config.yaml`:

```yaml
inputs:
  zeek:
    enabled: true
    path: /opt/zeek/logs/current/
```

The configured path must point to the log directory,
not an individual log file.

### 7. Generate and Verify Events

Start SecBridge before generating new events.

| Event | Test Command | Expected Log |
| --- | --- | --- |
| Connection | `curl https://example.com` | `conn.log` |
| DNS | `dig example.com` | `dns.log` |
| HTTP | `curl http://example.com` | `http.log` |

Monitor the supported log files:

```bash
tail -n 0 -F /opt/zeek/logs/current/conn.log
```

```bash
tail -n 0 -F /opt/zeek/logs/current/dns.log
```

```bash
tail -n 0 -F /opt/zeek/logs/current/http.log
```

Connection records may appear after connections close or expire.
Encrypted HTTPS traffic does not normally produce the same
HTTP details as unencrypted HTTP traffic.

For additional information, see
[Zeek Documentation](https://docs.zeek.org/).

---

## Syslog

SecBridge collects local and remote Syslog messages
from text log files.

Supported authentication events include SSH and PAM login,
logout, and authentication activity.

Sudo and general system messages currently use the
OCSF Base Event class with different activity identifiers.

### 1. Installation

On Ubuntu:

```bash
sudo apt update
sudo apt install -y rsyslog
sudo systemctl enable --now rsyslog
sudo systemctl status rsyslog
```

Common log locations:

```text
/var/log/syslog
/var/log/auth.log
```

### 2. Configure Log Formatting

SecBridge expects an ISO-style timestamp, hostname,
application name, optional process identifier, and message.

Example:

```text
2026-01-01T12:00:00+00:00 example-host sshd[1234]: Example message
```

Inspect existing logs:

```bash
tail -n 5 /var/log/syslog
tail -n 5 /var/log/auth.log
```

If the logs use an unsupported format, review the
Rsyslog configuration:

```bash
sudo nano /etc/rsyslog.conf
```

The following directive selects the ISO-style file template:

```text
$ActionFileDefaultTemplate RSYSLOG_FileFormat
```

Modify the existing template directive when appropriate.
Individual file output actions may specify their own templates.

Validate and restart Rsyslog after making changes:

```bash
sudo rsyslogd -N1
sudo systemctl restart rsyslog
```

Resolve configuration errors before restarting.

Existing log entries are not automatically converted.

### 3. File Permissions

Check log file ownership:

```bash
ls -l /var/log/syslog /var/log/auth.log
```

On Ubuntu, authorized users may require membership
in the `adm` group:

```bash
sudo usermod -aG adm "$USER"
```

Log out and log back in after changing group membership.

Verify read access:

```bash
test -r /var/log/syslog && echo "Syslog readable"
test -r /var/log/auth.log && echo "Auth log readable"
```

The `adm` group may provide access to other sensitive logs.
Only grant access to authorized users.

### 4. SecBridge Configuration

Configure Syslog in `config/config.yaml`:

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
```

Multiple files can be monitored simultaneously.
Remove paths that are unavailable or unnecessary.

### 5. Generate and Verify Events

Start SecBridge before generating new events.

| Event | Test Activity | Class UID |
| --- | --- | --- |
| System | `logger -t secbridge_test "SecBridge test"` | 0 |
| Sudo | `sudo whoami` | 0 |
| Authentication | Authorized SSH login or logout | 3002 |

For SSH testing, connect to an authorized account on a
configured SSH server:

```bash
ssh USERNAME@SERVER_ADDRESS
```

Replace the placeholders with the appropriate account
and server. Exit the session when finished.

Monitor raw Syslog events:

```bash
tail -n 0 -F /var/log/syslog /var/log/auth.log
```

Authentication logging depends on the system configuration.

For additional information, see
[Rsyslog Documentation](https://www.rsyslog.com/doc/).

---

## Remote Syslog

Remote machines can forward Syslog messages to an Rsyslog
receiver running on the SecBridge machine.

Rsyslog handles network transport. SecBridge reads the
received messages from a local file.

| Transport | Default Port | Encryption |
| --- | --- | --- |
| TCP | 5514/TCP | No |
| Mutual TLS | 6514/TCP | Yes |

Mutual TLS is recommended because it encrypts traffic
and authenticates both machines.

The following scripts configure remote collection:

| Script | Purpose |
| --- | --- |
| `setup_rsyslog_receiver.sh` | Configures the receiving machine |
| `setup_rsyslog_sender.sh` | Configures the sending machine |
| `enroll_rsyslog_client.sh` | Signs client certificates |

Complete the receiver, sender, certificate enrollment,
and firewall instructions in [Scripts](scripts.html).

After configuring remote forwarding, add the receiver's
log file to the Syslog input:

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      - /var/log/secbridge/remote.log
```

Include only the paths required for your environment.

Verify read access:

```bash
test -r /var/log/secbridge/remote.log && echo "Readable"
```

Generate a test message on the sender:

```bash
logger -t secbridge_test "Remote Syslog test"
```

Verify that the message arrives on the receiver:

```bash
tail -n 0 -F /var/log/secbridge/remote.log
```

If SecBridge is running, the message should be normalized
as an OCSF Base Event with class UID 0.

---

## Running and Verifying Inputs

### Enable Local Storage

To inspect normalized events locally, configure storage
in `config/config.yaml`:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Local storage is optional when forwarding events to
configured SIEM destinations.

### Start SecBridge

```bash
source .venv/bin/activate
python src/secbridge.py
```

SecBridge initially reads existing log files from the end.
Generate new events after starting the connector.

Only supported events that pass OCSF validation
are stored or forwarded.

### Monitor Normalized Events

From another terminal in the project directory:

```bash
tail -n 0 -F data/normalized.jsonl
```

For formatted JSON output, optionally install jq:

```bash
sudo apt install -y jq
```

Monitor formatted events:

```bash
tail -n 0 -F data/normalized.jsonl | jq --unbuffered .
```

### Filter and Count Events

Filter by input source:

```bash
jq -c 'select(.metadata.product.name == "Suricata")' data/normalized.jsonl
```

Replace `Suricata` with `Zeek` or `Syslog` as needed.

Filter by OCSF class:

```bash
jq -c 'select(.class_uid == 4003)' data/normalized.jsonl
```

Use the class UID from the supported inputs table.

Count events by source and class:

```bash
jq -r '[.metadata.product.name, .class_uid] | @tsv' data/normalized.jsonl | sort | uniq -c
```

Verify the OCSF version:

```bash
jq -r '.metadata.version' data/normalized.jsonl | sort | uniq -c
```

The expected OCSF version is 1.7.0.

If local storage is disabled, verify events using
the configured SIEM destinations.

See [Outputs](outputs.html) for destination verification
and [Testing](testing.html) for automated and live testing.

---

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Permission denied | Verify log ownership, directory access, and user groups |
| Suricata produces no logs | Check service status, capture interface, and EVE logging |
| Suricata produces no alerts | Verify detection rules and matching traffic |
| Zeek produces no logs | Check ZeekControl status and capture interface |
| Zeek events are not processed | Verify JSON logging and the configured directory |
| Zeek HTTP events are missing | Generate unencrypted HTTP traffic |
| DNS events are missing | Check the monitored interface and DNS traffic |
| Syslog events are not processed | Verify file paths and timestamp formatting |
| Authentication events are missing | Verify authentication logging |
| Remote logs are missing | Check transport, firewall, and receiver configuration |
| Mutual TLS fails | Verify certificates, identities, and CA trust |
| Normalized events are missing | Check enabled inputs and validation errors |
| Older events are missing | Generate new events after starting SecBridge |
| Storage file is missing | Verify storage settings and write permissions |

Cached or encrypted DNS traffic may not produce
the expected DNS records.

### Diagnostic Commands

Suricata:

```bash
sudo systemctl status suricata
sudo journalctl -u suricata -n 50 --no-pager
```

Zeek:

```bash
sudo /opt/zeek/bin/zeekctl status
sudo /opt/zeek/bin/zeekctl diag
```

Rsyslog:

```bash
sudo systemctl status rsyslog
sudo journalctl -u rsyslog -n 50 --no-pager
sudo rsyslogd -N1
```

Only run commands for installed services.

For remote Syslog troubleshooting, see [Scripts](scripts.html).
For general troubleshooting, see [Getting Started](getting-started.html).

## Security Considerations

- Only collect logs and monitor networks with authorization.
- Restrict access to raw and normalized security logs.
- Avoid running SecBridge as root.
- Prefer mutual TLS for remote Syslog forwarding.
- Never publish sensitive logs, credentials, or private keys.

OCSF validation verifies schema conformance, not the
trustworthiness or confidentiality of source events.

## Current Limitations

- Only the nine documented event mappings are supported.
- Native NetFlow and IPFIX ingestion are not implemented.
- Suricata and Zeek flow records are not native NetFlow records.
- Generic JSON and CEF inputs are not implemented.
- Dedicated DHCP, FTP, and NTP mappings are not implemented.
- Dedicated LDAP, Active Directory, and cloud authentication
  mappings are not implemented.
- SecBridge does not decrypt encrypted network traffic.
- Remote Syslog transport is handled by Rsyslog.

For additional project limitations and planned improvements,
see [Development](development.html).
