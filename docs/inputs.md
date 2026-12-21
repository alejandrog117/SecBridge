---
title: Inputs
layout: default
---

# Inputs

SecBridge collects security events from Suricata,
Zeek, and Syslog.

Multiple inputs can operate concurrently. Each input
is configured under `inputs` in `config/config.yaml`.

## Supported Inputs

| Input | Log Format | Supported Event Types |
| --- | --- | --- |
| Suricata | EVE JSON | `alert`, `flow`, `dns` |
| Zeek | JSON | `conn`, `dns`, `http` |
| Syslog | Text | `authentication`, `sudo`, `system` |

SecBridge monitors newly appended log entries and
handles log rotation and truncation.

Existing log entries are not automatically replayed.

## Input Configuration

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: true
    path: /opt/zeek/logs/current/

  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
```

Enable only the sources available in your environment.

The account running SecBridge must have read access
to the configured log files and directories.

See [Configuration](configuration.html) for configuration
loading and required fields.

## Suricata

SecBridge reads Suricata EVE JSON events from a
configured log file.

### Installation

On Ubuntu:

```bash
sudo apt install -y suricata
```

### Configuration

Edit `/etc/suricata/suricata.yaml`.

Ensure the existing EVE logging configuration
includes the required event types.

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

Preserve other required Suricata output settings.

For AF_PACKET installations, configure the monitored
network interface in the existing `af-packet` section.

Update detection rules and validate the configuration.

```bash
sudo suricata-update
sudo suricata -T -c /etc/suricata/suricata.yaml
```

Apply the configuration after successful validation.

```bash
sudo systemctl enable suricata
sudo systemctl restart suricata
```

### Verify Collection

```bash
tail -n 0 -F /var/log/suricata/eve.json
```

See the [Suricata Documentation](https://docs.suricata.io/)
for installation and capture configuration details.

## Zeek

SecBridge monitors the following Zeek JSON log files.

| File | Event Type |
| --- | --- |
| `conn.log` | `conn` |
| `dns.log` | `dns` |
| `http.log` | `http` |

### Configuration

Install Zeek using the
[Zeek Documentation](https://docs.zeek.org/).

For installations under `/opt/zeek`, configure the
monitored interface in:

```text
/opt/zeek/etc/node.cfg
```

Enable JSON logging by adding the following line
to `/opt/zeek/share/zeek/site/local.zeek`.

```text
@load policy/tuning/json-logs
```

Validate and deploy the configuration.

```bash
sudo /opt/zeek/bin/zeekctl check
sudo /opt/zeek/bin/zeekctl deploy
```

Adjust installation paths if Zeek is installed
in a different directory.

### Verify Collection

```bash
tail -n 0 -F /opt/zeek/logs/current/{conn,dns,http}.log
```

Individual log files may appear only after the
corresponding network activity occurs.

## Syslog

SecBridge reads authentication, sudo, and general
system events from configured Syslog files.

### Installation

On Ubuntu:

```bash
sudo apt install -y rsyslog
sudo systemctl enable --now rsyslog
```

### Log Format

SecBridge expects an ISO-style timestamp, hostname,
application name, and message.

```text
2026-01-01T12:00:00+00:00 example-host sshd[1234]: Example message
```

If necessary, update the existing file template
in `/etc/rsyslog.conf`.

```text
$ActionFileDefaultTemplate RSYSLOG_FileFormat
```

Validate and apply the configuration.

```bash
sudo rsyslogd -N1
sudo systemctl restart rsyslog
```

### Event Classification

| Event Type | Classification |
| --- | --- |
| `authentication` | Supported SSH and PAM authentication messages |
| `sudo` | Sudo messages containing command activity |
| `system` | Other supported Syslog messages |

### Verify Collection

Generate a system event.

```bash
logger -t secbridge_test "SecBridge input verification"
```

Check the configured log files.

```bash
tail -n 5 /var/log/syslog /var/log/auth.log
```

## Remote Syslog

SecBridge supports remote Syslog collection through
an Rsyslog receiver.

| Transport | Default Port | Encryption |
| --- | --- | --- |
| TCP | 5514 | No |
| Mutual TLS | 6514 | Yes |

Add the receiver's log file to the Syslog input.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      - /var/log/secbridge/remote.log
```

The receiver handles incoming network connections.
SecBridge monitors the resulting log file.

See [Scripts](scripts.html) for receiver, sender,
and certificate enrollment instructions.

## Input Filtering

Routing rules can select events using the original
input source and event type.

```yaml
routing:
  enabled: true
  rules:
    - name: Suricata Alerts
      filters:
        source: suricata
        event_type: alert
      outputs:
        - splunk
        - wazuh
      store: true
```

The selected destinations must also be globally enabled.

See [Routing](routing.html) for regular expressions,
multiple destinations, and rule priority.

## Verify Input Processing

Start SecBridge from the project directory.

```bash
source .venv/bin/activate
python -u src/secbridge.py
```

Generate new events and monitor local storage
when enabled by the configuration and routing rules.

```bash
tail -n 0 -F data/normalized.jsonl
```

## Troubleshooting

| Problem | Check |
| --- | --- |
| Permission denied | Log file and directory read access |
| Missing Suricata events | EVE logging and capture interface |
| Missing Suricata alerts | Installed detection rules |
| Missing Zeek events | JSON logging and configured directory |
| Missing Syslog events | File paths and timestamp format |
| Missing remote events | Rsyslog sender and receiver |
| Missing normalized events | Validation messages and routing rules |

## Related Documentation

- [Configuration](configuration.html)
- [Routing](routing.html)
- [Outputs](outputs.html)
- [Scripts](scripts.html)
- [Testing](testing.html)
