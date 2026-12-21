---
title: Graylog
layout: default
---

# Graylog Integration

SecBridge forwards validated OCSF events to Graylog
using the Graylog Extended Log Format (GELF) over UDP.

## 1. Create a GELF UDP Input

Open Graylog at `http://localhost:9000` or your
configured Graylog address.

1. Navigate to **System > Inputs**.
2. Select **GELF UDP**.
3. Select **Launch New Input**.
4. Configure the following settings.

| Setting | Value |
| --- | --- |
| Title | SecBridge GELF |
| Bind Address | `127.0.0.1` |
| Port | `12201` |

Save and start the input.

Use `127.0.0.1` when SecBridge and Graylog run on
the same machine. For remote deployments, bind the
input to an appropriate network interface.

## 2. Configure SecBridge

Update the `outputs` section in `config/config.yaml`.

```yaml
outputs:
  graylog:
    enabled: true
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

| Field | Description |
| --- | --- |
| `enabled` | Enable Graylog forwarding |
| `host` | Graylog hostname or IP address |
| `port` | GELF input port |
| `protocol` | Supported transport protocol (`udp`) |
| `compression` | Enable GZIP compression |
| `chunking` | Split large messages into GELF packets |

For remote deployments, replace `localhost` with
the Graylog server's address.

UDP does not guarantee delivery or provide encryption.

## 3. Configure Event Routing

When routing is disabled, Graylog receives all validated
events while its output is enabled.

The following example forwards DNS events from
Suricata and Zeek, along with failed Syslog
authentication attempts.

```yaml
routing:
  enabled: true

  rules:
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
        - graylog
      store: true

  default:
    outputs: []
    store: true
```

Enable the corresponding inputs to use these rules.

See [Event Routing](routing.html) for supported filters
and rule behavior.

## 4. Run SecBridge

From the SecBridge project directory, run:

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate a new event matching the configured routing rules.

A successful UDP transmission produces the following message.

```text
SecBridge: Event sent to Graylog via UDP.
```

Confirm receipt using Graylog Search.

## 5. Verify Events in Graylog

Open **Search** and select a time range containing
the generated events.

### All SecBridge Events

```text
source:SecBridge
```

### DNS Events

```text
source:SecBridge AND class_uid:4003
```

### Authentication Events

```text
source:SecBridge AND class_uid:3002
```

### Failed Authentication Events

```text
source:SecBridge AND full_message:"Failed password"
```

### High Severity Events

```text
source:SecBridge AND severity_id:4
```

Expand an event and inspect `full_message` to view
the complete normalized OCSF event.

## GELF Fields

SecBridge exposes selected OCSF fields for searching
and filtering in Graylog.

| Graylog Field | Description |
| --- | --- |
| `source` | SecBridge |
| `message` | OCSF class name or default event label |
| `full_message` | Complete OCSF event |
| `class_uid` | OCSF event class |
| `category_uid` | OCSF event category |
| `type_uid` | OCSF event type |
| `severity_id` | Original OCSF severity |
| `level` | Converted GELF severity |

## Integration Testing

Run the Graylog integration test to verify forwarding
and event retrieval.

```bash
bash tests/integration/test_graylog.sh
```

## Troubleshooting

| Problem | Check |
| --- | --- |
| Events missing | Verify the GELF input is running |
| Incorrect destination | Check the configured hostname and port |
| Events excluded | Check routing rules and enabled inputs |
| Large messages rejected | Enable compression and chunking |
| Search returns no results | Check the search query and time range |

## Related Documentation

- [Configuration](configuration.html)
- [Outputs](outputs.html)
- [Event Routing](routing.html)
- [Testing](testing.html)
