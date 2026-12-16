---
title: Graylog
layout: default
---

# Graylog Integration

SecBridge forwards validated OCSF events to Graylog
using the Graylog Extended Log Format (GELF) over UDP.

## Requirements

- A running Graylog installation.
- An active GELF UDP input.
- Network connectivity between SecBridge and Graylog.
- At least one enabled SecBridge input.

For installation instructions, see the official
[Graylog Documentation](https://go2docs.graylog.org/).

Complete the [Getting Started](getting-started.html)
instructions before continuing.

## Data Flow

```text
SecBridge
    |
Validated OCSF Event
    |
GELF Message
    |
Optional Compression and Chunking
    |
UDP Transport
    |
Graylog GELF Input
    |
Graylog Search
```

## Network Ports

| Service | Default Port | Purpose |
| --- | --- | --- |
| Web Interface and API | 9000/TCP | Configuration, searches, and integration testing |
| GELF UDP Input | 12201/UDP | SecBridge event forwarding |

Only the configured GELF UDP port is required
for normal SecBridge forwarding.

## 1. Create a GELF UDP Input

Open the Graylog web interface.

For a default local installation:

```text
http://localhost:9000
```

1. Navigate to System > Inputs.
2. Select GELF UDP.
3. Select Launch New Input.
4. Enter `SecBridge GELF` as the title.
5. Select the appropriate node or global input.
6. Configure the bind address.
7. Set the port to `12201`.
8. Save and start the input.

### Bind Address

| Address | Purpose |
| --- | --- |
| 127.0.0.1 | Local connections only |
| Specific interface IP | Connections through a selected interface |
| 0.0.0.0 | Connections through all IPv4 interfaces |

For local installations, use `127.0.0.1`.

For remote installations, select the appropriate
network interface and restrict access to authorized
senders.

## 2. Configure SecBridge

From the SecBridge project directory:

```bash
nano config/config.yaml
```

Update the Graylog settings under `outputs`:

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

Preserve the remaining configuration sections.

### Configuration Fields

| Field | Required | Default | Description |
| --- | --- | --- | --- |
| `enabled` | Yes, to activate | false | Enables Graylog forwarding |
| `host` | No | localhost | Graylog hostname or IP address |
| `port` | No | 12201 | GELF UDP listening port |
| `protocol` | No | udp | Transport protocol |
| `compression` | No | true | Enables gzip compression |
| `chunking` | No | true | Splits large messages into smaller packets |

Replace `localhost` with the Graylog server
hostname or IP address for remote installations.

The `host` setting must contain a hostname or
IP address, not a complete URL.

The configured port must match the Graylog
GELF UDP input.

Only UDP is currently supported.

### Compression and Chunking

Compression reduces message size using gzip.

Chunking divides large GELF messages into smaller
UDP packets that Graylog can reassemble.

| Setting | Implementation Limit |
| --- | --- |
| Maximum packet size | 1400 bytes |
| Chunk header size | 12 bytes |
| Maximum chunks per message | 128 |

Disabling chunking may prevent oversized messages
from being forwarded.

Compression and chunking do not provide encryption
or guaranteed delivery.

## 3. Run SecBridge

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Start SecBridge:

```bash
python src/secbridge.py
```

Generate new events using an enabled input.

For example, if Syslog is enabled:

```bash
logger -t secbridge_test "Graylog integration test"
```

See [Inputs](inputs.html) for Suricata and Zeek
event generation examples.

A successful UDP send produces the following message:

```text
SecBridge: Event sent to Graylog via UDP.
```

This confirms that SecBridge sent the UDP packets.
It does not confirm that Graylog received or indexed
the event.

## 4. Verify Events in Graylog

Open the Graylog web interface and navigate to Search.

Select a time range containing the generated events.

### Display All SecBridge Events

```text
source:SecBridge
```

### Filter by OCSF Class

The following example displays DNS events:

```text
source:SecBridge AND class_uid:4003
```

### Filter by OCSF Severity

The following example displays high-severity events:

```text
source:SecBridge AND severity_id:4
```

### Filter by OCSF Category

The following example displays network activity:

```text
source:SecBridge AND category_uid:4
```

See [Inputs](inputs.html) for supported event classes.

## 5. Inspect the Complete OCSF Event

1. Open a SecBridge message in Graylog.
2. Expand the message details.
3. Locate the `full_message` field.
4. Inspect the normalized JSON event.

The original security log source is identified by:

```text
metadata.product.name
```

The OCSF version is identified by:

```text
metadata.version
```

The expected OCSF version is 1.7.0.

Nested fields inside `full_message` may require
Graylog extractors or processing pipelines before
they become individually searchable.

## GELF Message Structure

SecBridge wraps normalized OCSF events inside
GELF-compatible messages.

| Field | Description |
| --- | --- |
| `version` | GELF version 1.1 |
| `host` | SecBridge |
| `short_message` | OCSF class name |
| `full_message` | Complete normalized OCSF event |
| `timestamp` | Event timestamp, when available |
| `level` | GELF severity level |
| `_class_uid` | OCSF event class |
| `_category_uid` | OCSF event category |
| `_type_uid` | OCSF event type |
| `_severity_id` | Original OCSF severity |

Graylog may remove the leading underscore from
additional GELF fields when indexing them.

SecBridge converts OCSF timestamps from milliseconds
to GELF timestamps in seconds.

### Severity Mapping

SecBridge converts OCSF severity values into
GELF severity levels.

| OCSF Severity | OCSF ID | GELF Level |
| --- | --- | --- |
| Unknown | 0 | 6 |
| Informational | 1 | 6 |
| Low | 2 | 5 |
| Medium | 3 | 4 |
| High | 4 | 3 |
| Critical | 5 | 2 |
| Fatal | 6 | 0 |
| Other | 99 | 6 |

The original OCSF severity remains available
in the additional `severity_id` field.

## Integration Testing

SecBridge includes a Graylog integration test:

```bash
bash tests/integration/test_graylog.sh
```

The test requires an active GELF UDP input
and authorized Graylog API access.

See [Testing](testing.html) for complete
test configuration and execution instructions.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| No messages received | Verify the GELF UDP input is running. |
| Incorrect port | Match the configured port to the GELF input. |
| Incorrect protocol | Verify GELF UDP is selected. |
| Remote messages missing | Check network connectivity and bind address. |
| Large messages missing | Check compression, chunking, and input limits. |
| No search results | Verify the time range and search filters. |
| Missing OCSF fields | Inspect `full_message` or configure field extraction. |
| Integration test fails | Verify GELF input and API access. |

Restart SecBridge after modifying its configuration.

## Security and Limitations

- Only GELF UDP is currently supported.
- UDP does not guarantee event delivery.
- Transport encryption is not implemented.
- Compression does not provide encryption.
- Automatic delivery retries are not implemented.
- Persistent output queues are not implemented.
- Use trusted networks for Graylog forwarding.

## Related Documentation

- [Outputs](outputs.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Testing](testing.html)
