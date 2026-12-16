---
title: Inputs
layout: default
---

# Inputs

SecBridge supports Suricata, Zeek, and Syslog.
Multiple inputs can be enabled and monitored simultaneously.

Complete the [Getting Started](getting-started.html)
instructions before configuring inputs.

## Supported Events

| Input | Event | OCSF Class | Class UID |
| --- | --- | --- | --- |
| Suricata | Flow | Network Activity | 4001 |
| Suricata | Alert | Detection Finding | 2004 |
| Suricata | DNS | DNS Activity | 4003 |
| Zeek | Connection | Network Activity | 4001 |
| Zeek | DNS | DNS Activity | 4003 |
| Zeek | HTTP | HTTP Activity | 4002 |
| Syslog | Authentication | Authentication | 3002 |
| Syslog | Sudo | Base Event | 0 |
| Syslog | System | Base Event | 0 |

## Suricata

SecBridge collects supported events from Suricata's
EVE JSON log file.

### Installation

On Ubuntu:

```bash
sudo apt install -y suricata
```

### Suricata Configuration

Edit the Suricata configuration file:

```bash
sudo nano /etc/suricata/suricata.yaml
```

Ensure the existing EVE logging configuration includes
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

Modify the existing configuration rather than replacing
the entire outputs section.

For AF_PACKET installations, configure the network
interface under the existing `af-packet` section.

```yaml
af-packet:
  - interface: YOUR_INTERFACE
```

Replace `YOUR_INTERFACE` with the monitored interface.

Update detection rules, validate the configuration,
and start Suricata.

```bash
sudo suricata-update
sudo suricata -T -c /etc/suricata/suricata.yaml
sudo systemctl enable --now suricata
sudo systemctl restart suricata
```

### SecBridge Configuration

Update the Suricata settings under `inputs`
in `config/config.yaml`.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json
```

Ensure SecBridge has read access to the configured file.

### Generate Test Events

| Event | Test Activity |
| --- | --- |
| DNS | `dig example.com` |
| Flow | `curl https://example.com` |
| Alert | Traffic matching an installed detection rule |

Monitor incoming Suricata events:

```bash
tail -n 0 -F /var/log/suricata/eve.json
```

Alert generation depends on installed detection rules.
Flow records may appear after connections close or expire.

See the [Suricata Documentation](https://docs.suricata.io/)
for additional configuration options.

## Zeek

SecBridge supports JSON-formatted `conn.log`,
`dns.log`, and `http.log` files.

### Installation

Follow the official
[Zeek Installation Documentation](https://docs.zeek.org/en/current/install.html).

The following examples assume Zeek is installed
under `/opt/zeek` and managed using ZeekControl.

### Zeek Configuration

Edit the node configuration:

```bash
sudo nano /opt/zeek/etc/node.cfg
```

Configure the monitored network interface:

```ini
[zeek]
type=standalone
host=localhost
interface=YOUR_INTERFACE
```

Enable JSON logging:

```bash
sudo nano /opt/zeek/share/zeek/site/local.zeek
```

Add the following line:

```text
@load policy/tuning/json-logs
```

Validate and deploy the configuration:

```bash
sudo /opt/zeek/bin/zeekctl check
sudo /opt/zeek/bin/zeekctl deploy
```

SecBridge requires JSON logs. The default
tab-separated format is not supported.

### SecBridge Configuration

```yaml
inputs:
  zeek:
    enabled: true
    path: /opt/zeek/logs/current/
```

The path must point to the Zeek log directory,
not an individual log file.

Ensure SecBridge has read access to the directory
and its log files.

### Generate Test Events

| Event | Test Command | Expected File |
| --- | --- | --- |
| Connection | `curl https://example.com` | `conn.log` |
| DNS | `dig example.com` | `dns.log` |
| HTTP | `curl http://example.com` | `http.log` |

Monitor the supported log files:

```bash
tail -n 0 -F /opt/zeek/logs/current/{conn,dns,http}.log
```

Some log files may not exist until the corresponding
network activity occurs.

See the [Zeek Documentation](https://docs.zeek.org/)
for additional configuration options.

## Syslog

SecBridge collects authentication, sudo, and system
events from local or remotely received Syslog files.

### Installation

On Ubuntu:

```bash
sudo apt install -y rsyslog
sudo systemctl enable --now rsyslog
```

### Log Format

SecBridge expects Syslog messages containing an ISO-style
timestamp, hostname, application name, and message.

Example:

```text
2026-01-01T12:00:00+00:00 example-host sshd[1234]: Example message
```

If necessary, modify the existing Rsyslog file template
in `/etc/rsyslog.conf`:

```text
$ActionFileDefaultTemplate RSYSLOG_FileFormat
```

Validate and restart Rsyslog after making changes:

```bash
sudo rsyslogd -N1
sudo systemctl restart rsyslog
```

### SecBridge Configuration

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
```

Include only the files required for your environment.
Ensure SecBridge has read access to each file.

### Generate Test Events

| Event | Test Activity |
| --- | --- |
| System | `logger -t secbridge_test "Test event"` |
| Sudo | `sudo whoami` |
| Authentication | Authorized SSH login or logout |

SSH testing requires an existing, configured SSH server.

Monitor incoming Syslog messages:

```bash
tail -n 0 -F /var/log/syslog /var/log/auth.log
```

See the [Rsyslog Documentation](https://www.rsyslog.com/doc/)
for additional configuration options.

## Remote Syslog

SecBridge supports remote Syslog collection through
an Rsyslog receiver.

| Transport | Default Port | Encrypted |
| --- | --- | --- |
| TCP | 5514 | No |
| Mutual TLS | 6514 | Yes |

Mutual TLS is recommended for remote collection.

SecBridge provides the following setup scripts:

| Script | Purpose |
| --- | --- |
| `setup_rsyslog_receiver.sh` | Configure the receiver |
| `setup_rsyslog_sender.sh` | Configure the sender |
| `enroll_rsyslog_client.sh` | Enroll client certificates |

Follow the [Scripts](scripts.html) instructions
to configure remote collection.

Add the received log file to the Syslog input:

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/secbridge/remote.log
```

Rsyslog handles network transport. SecBridge reads
the received messages from the configured file.

Generate a test message on the sending machine:

```bash
logger -t secbridge_test "Remote Syslog test"
```

Verify reception on the receiving machine:

```bash
tail -n 0 -F /var/log/secbridge/remote.log
```

## Verify Input Processing

Enable local storage if you want to inspect
normalized events directly:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Start SecBridge:

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate new events using the test activities above.

Monitor normalized events from another terminal:

```bash
tail -n 0 -F data/normalized.jsonl
```

SecBridge initially reads existing log files from
the end. Only supported events that pass OCSF
validation are stored or forwarded.

If local storage is disabled, verify events through
the enabled SIEM destinations.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| Permission denied | Verify read access to the configured logs. |
| Suricata events missing | Check EVE logging and capture settings. |
| Suricata alerts missing | Verify installed detection rules. |
| Zeek events missing | Verify JSON logging and the log directory. |
| Syslog events missing | Check file paths and timestamp formatting. |
| Remote events missing | Verify the Rsyslog sender and receiver. |
| Normalized events missing | Check enabled inputs and validation errors. |

Only monitor authorized networks and restrict access
to raw and normalized security logs.

## Related Documentation

- [Configuration](configuration.html)
- [Outputs](outputs.html)
- [Scripts](scripts.html)
- [Testing](testing.html)
