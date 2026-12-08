
---
title: Configuration
layout: default
---

# Configuration

SecBridge uses a YAML configuration file to manage
inputs, outputs, and local storage.

Users can enable or disable individual integrations
without modifying the Python source code.

## Configuration Files

| File | Purpose |
| --- | --- |
| `config/config.example.yaml` | Example configuration provided with SecBridge |
| `config/config.yaml` | User-specific configuration |

Create a local configuration file if one does not
already exist.

```bash
cp -n config/config.example.yaml config/config.yaml
```

Open the configuration file.

```bash
nano config/config.yaml
```

The local configuration file is excluded from Git
to prevent user-specific settings from being committed
to the repository.

## Example Configuration

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: true
    path: /opt/zeek/logs/current/

  syslog:
    enabled: false
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      # Optional: requires remote Rsyslog receiver setup
      # - /var/log/secbridge/remote.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: false
    path: data/wazuh_events.jsonl

  graylog:
    enabled: false
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

## Input Configuration

The inputs section controls which security log
sources SecBridge monitors.

### Suricata

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables Suricata collection |
| `path` | Location of the Suricata eve.json file |

### Zeek

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables Zeek collection |
| `path` | Directory containing Zeek log files |

SecBridge monitors the following Zeek log files:

- conn.log
- dns.log
- http.log

Zeek must be configured to generate JSON logs.

### Syslog

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables Syslog collection |
| `paths` | List of Syslog files to monitor |

Multiple Syslog files can be monitored simultaneously.

For remote Syslog collection, add the receiver's
log file to the list.

```yaml
syslog:
  enabled: true
  paths:
    - /var/log/syslog
    - /var/log/auth.log
    - /var/log/secbridge/remote.log
```

Remote Syslog collection requires a configured
Rsyslog receiver.

See [Inputs](inputs.html) and [Scripts](scripts.html)
for setup instructions.

## Local Storage Configuration

The storage section controls whether validated
OCSF events are saved locally.

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables local storage |
| `path` | Location of the normalized JSONL file |

Example:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

To disable local storage:

```yaml
storage:
  enabled: false
  path: data/normalized.jsonl
```

Disabling local storage does not prevent events
from being forwarded to enabled SIEM outputs.

The Wazuh output uses a separate JSONL file and
is controlled independently.

## Output Configuration

The outputs section controls where validated
OCSF events are forwarded.

Multiple outputs can be enabled simultaneously.

### Splunk

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables Splunk forwarding |
| `url` | Splunk HTTP Event Collector address |
| `token_env` | Environment variable containing the HEC token |
| `verify_ssl` | Enables or disables certificate verification |

Example:

```yaml
splunk:
  enabled: true
  url: https://localhost:8088
  token_env: SPLUNK_HEC_TOKEN
  verify_ssl: true
```

Replace localhost with the Splunk server's hostname
or IP address if Splunk is installed remotely.

SecBridge automatically adds the HEC event endpoint
when it is not included in the URL.

### Wazuh

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables the Wazuh output |
| `path` | JSONL file monitored by the Wazuh log collector |

Example:

```yaml
wazuh:
  enabled: true
  path: data/wazuh_events.jsonl
```

Wazuh must be configured to monitor this file
using an agent or manager log collector.

SecBridge does not forward events directly to
the Wazuh API.

### Graylog

| Setting | Description |
| --- | --- |
| `enabled` | Enables or disables Graylog forwarding |
| `host` | Graylog server hostname or IP address |
| `port` | GELF input listening port |
| `protocol` | Transport protocol, currently UDP only |
| `compression` | Enables GELF message compression |
| `chunking` | Allows large GELF messages to be split into chunks |

Example:

```yaml
graylog:
  enabled: true
  host: localhost
  port: 12201
  protocol: udp
  compression: true
  chunking: true
```

Graylog must have a GELF UDP input configured
to receive events on the specified port.

UDP does not provide encryption or guaranteed
event delivery.

For SIEM connection instructions, see
[Outputs](outputs.html).

## Environment Variables

SecBridge uses an environment variable to store
the Splunk HEC token instead of placing it
directly in the YAML configuration file.

The default environment variable is:

```text
SPLUNK_HEC_TOKEN
```

Enter the token without displaying it in the terminal.

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Run SecBridge from the same terminal.

```bash
python src/secbridge.py
```

The environment variable is available to SecBridge
for the current shell session.

To remove the environment variable:

```bash
unset SPLUNK_HEC_TOKEN
```

Do not commit authentication tokens, passwords,
private keys, or other credentials to GitHub.

## File Paths

SecBridge supports absolute and relative file paths.

An absolute path specifies the complete location
of a file or directory.

```text
/var/log/suricata/eve.json
```

A relative path is resolved from the SecBridge
project directory.

```text
data/normalized.jsonl
```

Ensure the user running SecBridge has the necessary
permissions to access configured paths.

## Using a Custom Configuration

By default, SecBridge uses config/config.yaml
when it exists.

If the local configuration does not exist,
SecBridge uses config/config.example.yaml.

To specify a different configuration file:

```bash
python src/secbridge.py --config /path/to/config.yaml
```

Restart SecBridge after modifying its configuration
for the changes to take effect.

## Configuration Recommendations

- Enable only the inputs and outputs being used.
- Keep certificate verification enabled.
- Store credentials in environment variables.
- Verify log paths and file permissions.
- Use authorized and trusted destination addresses.
- Keep sensitive configuration files out of Git.
- Enable local storage when testing new integrations.
- Use spaces instead of tabs for YAML indentation.

## Troubleshooting

If SecBridge fails to load its configuration:

- Check YAML indentation.
- Verify that setting names are correct.
- Check that required sections are present.
- Use true or false for Boolean settings.
- Verify configured file paths.
- Check required environment variables.

For additional troubleshooting, see
[Getting Started](getting-started.html).
