---
title: Configuration
layout: default
---

# Configuration

SecBridge uses a single YAML configuration file to
control log collection, routing, local storage,
and SIEM forwarding.

## Configuration File

Configuration files are located in the `config/`
directory under the SecBridge project root.

| File | Purpose |
| --- | --- |
| `config/config.example.yaml` | Configuration template |
| `config/config.yaml` | User-specific configuration |

Create and edit the local configuration file.

```bash
cp -n config/config.example.yaml config/config.yaml
nano config/config.yaml
```

The local configuration file is excluded from Git.

Do not store authentication tokens or passwords
directly in the YAML file.

## Configuration Loading

SecBridge loads one configuration file at startup
using the following order.

1. A custom file specified using `--config`.
2. `config/config.yaml`, if it exists.
3. `config/config.example.yaml` as a fallback.

To use a custom configuration file:

```bash
python src/secbridge.py --config /path/to/config.yaml
```

Relative storage and Wazuh output paths are resolved
from the SecBridge project directory.

Use absolute paths for input log files and directories.

Restart SecBridge after modifying the configuration.

## Configuration Structure

| Section | Required | Purpose |
| --- | --- | --- |
| `inputs` | Yes | Log collection |
| `storage` | Yes | Local JSONL storage |
| `outputs` | Yes | SIEM destinations |
| `routing` | No | Event filtering and destination selection |

Each section must be a YAML mapping.

Use `true` or `false` to enable or disable components.

## Minimal Working Configuration

The following configuration collects Suricata events
and stores normalized OCSF events locally.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

storage:
  enabled: true
  path: data/normalized.jsonl

outputs: {}
```

Suricata must be generating EVE JSON logs at the
configured location.

No SIEM connection or additional SecBridge
configuration file is required.

## Input Settings

Multiple inputs can be enabled simultaneously.

| Input | Path Field | Example |
| --- | --- | --- |
| Suricata | `path` | `/var/log/suricata/eve.json` |
| Zeek | `path` | `/opt/zeek/logs/current/` |
| Syslog | `paths` | `/var/log/syslog`, `/var/log/auth.log` |

Each enabled input requires its corresponding
log file or directory.

Syslog accepts a list of log files.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
```

Remote Syslog collection requires an Rsyslog receiver.
Add the receiver's log file to `paths`.

See [Inputs](inputs.html) for source-specific setup.

## Local Storage

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

| Field | Required | Purpose |
| --- | --- | --- |
| `enabled` | Yes | Enable or disable local storage |
| `path` | When enabled | Destination JSONL file |

Validated events selected for storage are appended
to the configured file.

Disabling storage does not delete existing events.
Previously stored events are not automatically
forwarded when a SIEM is enabled.

Automatic retention and storage rotation are not
currently implemented.

## Output Settings

Multiple SIEM destinations can be enabled simultaneously.

```yaml
outputs:
  splunk:
    enabled: false
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl

  graylog:
    enabled: true
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

Disabled outputs do not require connection settings.

| Destination | Configuration Fields | Setup |
| --- | --- | --- |
| Splunk | `url`, `token_env`, `verify_ssl` | [Splunk](splunk.html) |
| Wazuh | `path` | [Wazuh](wazuh.html) |
| Graylog | `host`, `port`, `protocol`, `compression`, `chunking` | [Graylog](graylog.html) |

Use separate files for local storage and Wazuh
output to prevent duplicate writes.

See [Outputs](outputs.html) for destination requirements.

## Routing and Filtering

Routing controls which validated events are forwarded
to each destination and stored locally.

```yaml
routing:
  enabled: true

  rules:
    - name: Failed Authentication
      filters:
        source: syslog
        event_type: authentication
        regex: 'Failed password'
      outputs:
        - wazuh
        - graylog
      store: true

  default:
    outputs: []
    store: true
```

This example forwards matching failed authentication
events to Wazuh and Graylog while storing all
validated events locally.

### Routing Behavior

- Routing is disabled by default.
- Disabled routing forwards events to all enabled outputs.
- Global storage and output settings take precedence.
- All filters within a rule must match.
- Matching rules combine their destinations.
- Duplicate destinations are removed.
- Unmatched events follow the default configuration.

Events are processed individually without a configurable
forwarding interval or batch size.

Network interface selection follows the operating
system's routing table.

See [Routing](routing.html) for supported filters,
routing priority, and additional examples.

## Additional Requirements

SecBridge requires one primary YAML configuration file.

External integrations may require additional setup.

| Integration | Requirement |
| --- | --- |
| Suricata | EVE JSON logging |
| Zeek | JSON logging |
| Remote Syslog | Rsyslog receiver |
| Splunk | HEC configuration and token |
| Wazuh | Configured JSONL log collector |
| Graylog | GELF UDP input |

## Configuration Validation

SecBridge validates required configuration sections
and enabled routing rules during startup.

Routing validation includes filter names, regular
expression syntax, output destinations, and
storage settings.

Complete field-level validation for all input and
output settings is not currently implemented.

Start SecBridge using the configured settings.

```bash
python -u src/secbridge.py
```

Verify the startup messages for enabled inputs,
outputs, storage, and routing rules.

## Related Documentation

- [Getting Started](getting-started.html)
- [Inputs](inputs.html)
- [Routing](routing.html)
- [Outputs](outputs.html)
- [Architecture](architecture.html)
