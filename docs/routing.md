---
title: Routing
layout: default
---

# Rules-Based Routing

SecBridge allows users to control where security events
are forwarded and whether they are stored locally.

Events can be filtered by source, event type, and
regular expression patterns.

## Configuration

Routing is configured in `config/config.yaml`,
located in the project's root directory.

No additional routing configuration files are required.

SecBridge loads the configuration during startup.
Restart SecBridge after making changes.

Routing is optional and disabled by default.

```yaml
routing:
  enabled: false
```

| Setting | Behavior |
| --- | --- |
| Enabled | Apply configured routing rules |
| Disabled | Forward to all enabled outputs |
| Section omitted | Same behavior as disabled |

Local storage remains subject to the global
storage configuration.

## Supported Configuration Fields

| Field | Required | Default | Description |
| --- | --- | --- | --- |
| `enabled` | No | `false` | Enable routing |
| `rules` | No | `[]` | List of routing rules |
| `name` | Yes, per rule | None | Rule name |
| `filters` | No | `{}` | Event matching conditions |
| `outputs` | No | `[]` | Selected SIEM destinations |
| `store` | No | `false` | Store matching events locally |
| `default.outputs` | No | `[]` | Destinations for unmatched events |
| `default.store` | No | `true` | Store unmatched events locally |

## Supported Filters

| Filter | Description | Example |
| --- | --- | --- |
| `source` | Original log source | `suricata` |
| `event_type` | Original log classification | `alert` |
| `regex` | Pattern matching against the original event | `Failed password` |

All filters within a rule must match.

Source and event type values are case-sensitive.
Regular expressions use Python's `re` module.

A rule without filters matches every event.

### Supported Event Types

| Source | Event Types |
| --- | --- |
| `suricata` | `alert`, `flow`, `dns` |
| `zeek` | `conn`, `dns`, `http` |
| `syslog` | `authentication`, `sudo`, `system` |

## Routing Example

Add or replace the `routing` section in
`config/config.yaml`.

Configure and enable the required inputs, outputs,
and local storage before using this example.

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

    - name: DNS Monitoring
      filters:
        event_type: dns
      outputs:
        - graylog
      store: true

    - name: Failed Authentication
      filters:
        source: syslog
        event_type: authentication
        regex: 'Failed password|authentication failure'
      outputs:
        - wazuh
        - graylog
      store: true

    - name: Zeek Monitoring
      filters:
        source: zeek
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
| Suricata Alert | Yes | Yes | No | Yes |
| Suricata DNS | No | No | Yes | Yes |
| Suricata Flow | No | No | No | Yes |
| Zeek Connection | Yes | No | No | No |
| Zeek DNS | Yes | No | Yes | Yes |
| Zeek HTTP | Yes | No | No | No |
| Failed SSH Password | No | Yes | Yes | Yes |
| Successful SSH Login | No | No | No | Yes |

## Routing Priority

SecBridge evaluates all configured rules for each
validated event.

- Global output and storage settings take precedence.
- Routing rules cannot activate disabled destinations.
- All matching rules contribute their destinations.
- Duplicate destinations are removed.
- Local storage is requested if any matching rule
  specifies `store: true`.
- Default routing applies only when no rules match.

Rule order does not determine priority.
First-match and numeric priority settings are
not currently supported.

For example, a Zeek DNS event matches both the DNS
Monitoring and Zeek Monitoring rules. It is forwarded
to Graylog and Splunk and stored locally.

## Storage and Forwarding

| Outputs | Store | Behavior |
| --- | --- | --- |
| Selected | `true` | Forward and store |
| Selected | `false` | Forward only |
| Empty | `true` | Store locally only |
| Empty | `false` | Discard |

These behaviors apply after all matching rules
have been evaluated and global settings applied.

## Forwarding Frequency and Network Settings

SecBridge processes events continuously as new
log entries become available.

Validated events are forwarded individually to
selected destinations without a scheduled interval.

| Destination | Method | Default Port |
| --- | --- | --- |
| Splunk | HTTPS HEC | 8088 |
| Wazuh | Local JSONL file | N/A |
| Graylog | GELF UDP | 12201 |
| Local Storage | JSONL file | N/A |

Destination addresses and ports are configured
under `outputs` in `config/config.yaml`.

Network interface selection follows the operating
system's routing table. SecBridge does not currently
support explicit network interface binding or
configurable forwarding intervals.

Previously stored local events are not automatically
replayed when an output is enabled.

## Related Documentation

- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Testing](testing.html)
