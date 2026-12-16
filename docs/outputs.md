---
title: Outputs
layout: default
---

# Outputs

SecBridge forwards validated OCSF events to enabled SIEM
destinations and optionally stores them locally.

Multiple outputs can be enabled simultaneously and
configured independently.

## Supported Outputs

| Output | Integration Method | Default Port | Setup Guide |
| --- | --- | --- | --- |
| Splunk | HTTP Event Collector (HEC) | 8088/TCP | [Splunk](splunk.html) |
| Wazuh | JSONL file and log collector | N/A | [Wazuh](wazuh.html) |
| Graylog | GELF UDP | 12201/UDP | [Graylog](graylog.html) |
| Local Storage | JSONL file | N/A | [Local Storage](#local-storage) |

Complete the [Getting Started](getting-started.html)
instructions and configure at least one supported input
before enabling an output.

## Local Storage

SecBridge can store validated OCSF events locally,
with or without an enabled SIEM destination.

Configure local storage in `config/config.yaml`:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Each line in the file contains an individual
normalized JSON event.

Monitor stored events:

```bash
tail -n 0 -F data/normalized.jsonl
```

View the five most recent events:

```bash
tail -n 5 data/normalized.jsonl
```

To disable local storage:

```yaml
storage:
  enabled: false
  path: data/normalized.jsonl
```

Disabling local storage does not delete existing
files or prevent forwarding to enabled SIEMs.

Previously stored events are not automatically
forwarded when a SIEM output is enabled.

The Wazuh output file is configured independently
of local storage.

Automatic retention and rotation of stored events
are not currently implemented.

## Multiple Outputs

SecBridge supports multiple enabled destinations
within the same configuration.

```text
Validated OCSF Event
         |
         +----> Optional Local Storage
         |
     Output Manager
         |
         +----> Splunk
         |
         +----> Wazuh
         |
         +----> Graylog
```

Example configuration:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: true
    url: https://SPLUNK_HOST:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl

  graylog:
    enabled: true
    host: GRAYLOG_HOST
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

Replace the example hostnames with the actual
destination addresses.

Each destination must be installed and configured
before enabling its output.

Use separate file paths for local storage and Wazuh.

## Running SecBridge

Activate the virtual environment:

```bash
source .venv/bin/activate
```

If Splunk is enabled, configure the HEC token:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Start SecBridge:

```bash
python src/secbridge.py
```

Generate new events using an enabled input.
See [Inputs](inputs.html) for examples.

Verify that events appear at each enabled destination.

Press Ctrl+C to stop SecBridge.

## Output Error Handling

SecBridge forwards events to enabled SIEM outputs
sequentially.

If one destination encounters an error, SecBridge
attempts to continue forwarding to the remaining
destinations.

Automatic delivery retries and persistent output
queues are not currently implemented.

A successful forwarding operation does not always
guarantee successful indexing at the destination.

## Integration Testing

| Destination | Test Command |
| --- | --- |
| Splunk | `bash tests/integration/test_splunk.sh` |
| Wazuh | `bash tests/integration/test_wazuh.sh` |
| Graylog | `bash tests/integration/test_graylog.sh` |

Each test requires its corresponding SIEM to be
installed and configured.

See [Testing](testing.html) for complete instructions.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| No events received | Verify enabled inputs and validation results. |
| Connection failure | Check destination addresses, ports, and services. |
| Authentication failure | Verify credentials and environment variables. |
| Permission denied | Verify output file and directory permissions. |
| Missing search results | Check the destination index and time range. |

Restart SecBridge after modifying its configuration.

## Security Considerations

- Keep credentials and authentication tokens private.
- Use HTTPS with certificate verification for Splunk.
- Restrict access to Wazuh and local JSONL files.
- Use trusted networks for unencrypted Graylog UDP traffic.
- Monitor local storage usage.

## Related Documentation

- [Splunk](splunk.html)
- [Wazuh](wazuh.html)
- [Graylog](graylog.html)
- [Configuration](configuration.html)
- [Testing](testing.html)
- [Development](development.html)
