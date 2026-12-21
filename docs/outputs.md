---
title: Outputs
layout: default
---

# Outputs

SecBridge forwards validated OCSF events to supported
SIEM platforms and optionally stores them locally.

Multiple destinations can be enabled simultaneously.
Routing rules determine which events each destination
receives.

## Supported Outputs

| Destination | Integration Method | Default Port | Setup |
| --- | --- | --- | --- |
| Splunk | HTTP Event Collector | 8088/TCP | [Splunk](splunk.html) |
| Wazuh | JSONL file collection | N/A | [Wazuh](wazuh.html) |
| Graylog | GELF UDP | 12201/UDP | [Graylog](graylog.html) |
| Local Storage | JSONL file | N/A | [Local Storage](#local-storage) |

## Output Configuration

SIEM destinations are configured under `outputs`
in `config/config.yaml`.

```yaml
outputs:
  splunk:
    enabled: true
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

Enable only destinations configured in your environment.

Each destination requires its corresponding external
service or log collector.

See the individual setup guides for connection
settings, authentication, and verification.

## Local Storage

Local storage is configured independently of SIEM outputs.

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Each line contains one normalized OCSF event.

Monitor newly stored events.

```bash
tail -n 0 -F data/normalized.jsonl
```

Use separate file paths for local storage and
Wazuh output to prevent duplicate writes.

Previously stored events are not automatically
forwarded when a SIEM is enabled.

Automatic retention and rotation are not
currently implemented.

## Selective Forwarding

Routing rules determine which enabled destinations
receive each event.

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

    - name: Network Connections
      filters:
        source: zeek
        event_type: conn
      outputs:
        - splunk
      store: false

  default:
    outputs: []
    store: true
```

### Expected Results

| Event | Splunk | Wazuh | Graylog | Storage |
| --- | --- | --- | --- | --- |
| Failed SSH Password | No | Yes | Yes | Yes |
| Zeek Connection | Yes | No | No | No |
| Unmatched Event | No | No | No | Yes |

Global output settings take precedence over routing
rules. Disabled destinations cannot receive events.

When routing is disabled, validated events are
forwarded to all enabled SIEM outputs.

See [Routing](routing.html) for additional examples.

## Forwarding Behavior

- Events are forwarded individually after validation.
- Selected output handlers run sequentially.
- Duplicate destination selections are removed.
- An output failure does not prevent attempts
  to reach remaining destinations.
- Automatic delivery retries are not implemented.
- Outgoing traffic follows the operating system's
  network routing configuration.

## Delivery Verification

| Destination | Verification |
| --- | --- |
| Splunk | Search the configured index for SecBridge events |
| Wazuh | Verify JSONL collection and search archived events |
| Graylog | Search for `source:SecBridge` |
| Local Storage | Inspect the configured JSONL file |

Successful forwarding does not guarantee downstream
indexing or alert generation.

Graylog uses UDP without delivery confirmation.
Wazuh requires a configured log collector.

## Integration Testing

| Destination | Test Command |
| --- | --- |
| Splunk | `bash tests/integration/test_splunk.sh` |
| Wazuh | `bash tests/integration/test_wazuh.sh` |
| Graylog | `bash tests/integration/test_graylog.sh` |
| Routing | `bash tests/integration/test_routing.sh` |
| Multi-Source Routing | `bash tests/integration/test_multisource_routing.sh` |
| Live Splunk Routing | `bash tests/integration/test_live_splunk_routing.sh` |

See [Testing](testing.html) for prerequisites,
test coverage, and expected results.

## Troubleshooting

| Problem | Check |
| --- | --- |
| No events received | Enabled inputs and validation results |
| Unexpected destinations | Matching rules and default routing |
| Connection failure | Destination address, port, and service |
| Authentication failure | Credentials and environment variables |
| Missing Wazuh events | Monitored file path and log collector |
| Missing Graylog events | GELF UDP input and destination port |
| Missing search results | Index configuration and time range |

## Related Documentation

- [Configuration](configuration.html)
- [Routing](routing.html)
- [Splunk](splunk.html)
- [Wazuh](wazuh.html)
- [Graylog](graylog.html)
- [Testing](testing.html)
