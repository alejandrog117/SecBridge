---
title: Configuration
layout: default
---

# Configuration

SecBridge uses a YAML configuration file to control
log collection, local storage, and SIEM forwarding.

## Configuration File

| File | Purpose |
| --- | --- |
| `config/config.example.yaml` | Default configuration template |
| `config/config.yaml` | User-specific configuration |

Create and edit the local configuration file.

```bash
cp -n config/config.example.yaml config/config.yaml
nano config/config.yaml
```

The local configuration file is excluded from Git.

Do not store authentication tokens or passwords
directly in the YAML file.

### Configuration Loading

SecBridge loads configuration files in the following order:

1. A custom file specified using `--config`.
2. `config/config.yaml`, if it exists.
3. `config/config.example.yaml` as a fallback.

To use a custom configuration:

```bash
python src/secbridge.py --config /path/to/config.yaml
```

The default configuration files are located relative
to the SecBridge project directory.

Relative input, storage, and output paths are resolved
from the project directory.

Restart SecBridge after changing its configuration.

## Configuration Structure

The following three sections are required.

| Section | Purpose |
| --- | --- |
| `inputs` | Security log collection |
| `storage` | Optional local JSONL storage |
| `outputs` | SIEM forwarding |

Each section must be a valid YAML mapping.

Use `true` or `false` to enable or disable components.

## Minimal Working Configuration

The following example collects Suricata events and
stores validated OCSF events locally without a SIEM.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: false
    path: /opt/zeek/logs/current/

  syslog:
    enabled: false
    paths:
      - /var/log/syslog
      - /var/log/auth.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false

  wazuh:
    enabled: false

  graylog:
    enabled: false
```

Suricata must be installed and generating EVE JSON logs
at the configured location.

## Input Settings

Multiple inputs can be enabled simultaneously.

| Input | Field | Purpose |
| --- | --- | --- |
| Suricata | `enabled` | Enable or disable collection |
| Suricata | `path` | EVE JSON log file |
| Zeek | `enabled` | Enable or disable collection |
| Zeek | `path` | Directory containing Zeek JSON logs |
| Syslog | `enabled` | Enable or disable collection |
| Syslog | `paths` | List of Syslog files |

Enable at least one supported input and provide its
corresponding log location.

### Remote Syslog

Remote Syslog collection requires a configured
Rsyslog receiver.

Add the receiver's log file to the Syslog paths.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/secbridge/remote.log
```

SecBridge monitors the received log file rather than
directly listening for Syslog network connections.

See [Inputs](inputs.html) for log source setup.

## Local Storage Settings

| Field | Example | Purpose |
| --- | --- | --- |
| `enabled` | `true` | Enable or disable local storage |
| `path` | `data/normalized.jsonl` | Normalized event file |

The `enabled` field is required. Provide `path`
when local storage is enabled.

Validated events are appended to the configured JSONL file.

Local storage operates independently of SIEM forwarding.

Disabling storage does not delete previously saved events.
Previously stored events are not automatically forwarded
when a SIEM output is enabled.

Automatic retention and storage rotation are not
currently implemented.

## Output Settings

Multiple SIEM outputs can be enabled simultaneously.

Disabled outputs do not require connection settings.

### Splunk

```yaml
splunk:
  enabled: true
  url: https://localhost:8088
  token_env: SPLUNK_HEC_TOKEN
  verify_ssl: true
```

| Field | Purpose |
| --- | --- |
| `enabled` | Enable or disable forwarding |
| `url` | HTTP Event Collector address |
| `token_env` | Environment variable containing the HEC token |
| `verify_ssl` | Enable or disable certificate verification |

Provide the destination URL and HEC token environment
variable when configuring Splunk.

Keep certificate verification enabled.

### Wazuh

```yaml
wazuh:
  enabled: true
  path: data/wazuh_events.jsonl
```

| Field | Purpose |
| --- | --- |
| `enabled` | Enable or disable the Wazuh output |
| `path` | JSONL file monitored by Wazuh |

Wazuh requires a configured agent or manager log collector.

Use separate files for local storage and Wazuh output
to avoid duplicate writes.

### Graylog

```yaml
graylog:
  enabled: true
  host: localhost
  port: 12201
  protocol: udp
  compression: true
  chunking: true
```

| Field | Purpose |
| --- | --- |
| `enabled` | Enable or disable forwarding |
| `host` | Graylog hostname or IP address |
| `port` | GELF input port |
| `protocol` | Transport protocol (UDP only) |
| `compression` | Enable GELF compression |
| `chunking` | Enable GELF message chunking |

Graylog requires a configured GELF UDP input.

UDP does not guarantee delivery or provide encryption.

Place the desired output settings under the `outputs`
section of the configuration file.

See [Outputs](outputs.html) for destination setup.

## Event Routing and Filtering

SecBridge currently uses a shared event processing pipeline.

```text
Enabled Inputs
      |
OCSF Normalization
      |
OCSF Validation
      |
Validated Event
      |
      +-- Local Storage (if enabled)
      +-- Splunk (if enabled)
      +-- Wazuh (if enabled)
      +-- Graylog (if enabled)
```

### Routing Behavior

- Enabled inputs are monitored concurrently.
- Unsupported or invalid events are not forwarded.
- Validated events are stored locally if enabled.
- Each validated event is sent to all enabled outputs.
- Output handlers are called sequentially.
- An exception in one output does not prevent attempts
  to send the event to other enabled outputs.

### Forwarding Frequency

Events are processed and forwarded individually
as they are collected and validated.

There is no configurable forwarding interval
or batch size.

### Routing Priority

Outputs are processed in their configuration order.

Configurable routing priorities are not currently supported.

### Destination Filtering

Per-destination filtering is not currently supported.

Users can enable or disable entire output destinations,
but cannot assign specific event types or log sources
to individual destinations.

### Network Interface

SecBridge does not provide a network interface
selection setting for SIEM forwarding.

Outgoing network traffic follows the operating
system's routing configuration.

## Additional Configuration

SecBridge uses one primary YAML configuration file.

Additional settings may be required by external integrations.

| Integration | Additional Configuration |
| --- | --- |
| Suricata | EVE JSON logging |
| Zeek | JSON logging |
| Remote Syslog | Rsyslog receiver and optional TLS certificates |
| Splunk | HEC configuration and authentication token |
| Wazuh | Agent or manager log collector |
| Graylog | GELF UDP input |

### Splunk Authentication

For the default HEC token environment variable:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

The environment variable name must match `token_env`.

Start SecBridge from the same terminal.

## Configuration Validation

Check YAML syntax before starting SecBridge.

```bash
python -c "import yaml; yaml.safe_load(open('config/config.yaml')); print('Valid YAML')"
```

SecBridge checks that the configuration contains
the required `inputs`, `storage`, and `outputs` mappings.

Complete field-level and type validation is not
currently implemented.

Start SecBridge with the intended configuration.

```bash
python src/secbridge.py --config config/config.yaml
```

Generate new supported events and verify that they
appear in the enabled destinations.

## Related Documentation

- [Getting Started](getting-started.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Architecture](architecture.html)
