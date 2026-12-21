---
title: Architecture
layout: default
---

# Architecture

SecBridge uses a modular architecture to collect,
normalize, validate, route, and forward security events.

Input readers, OCSF mappers, routing rules, and output
handlers operate as separate components.

## Event Processing Pipeline

```text
Suricata       Zeek       Syslog
    |            |           |
    +------------+-----------+
                 |
           Input Manager
                 |
            Event Queue
                 |
        OCSF Normalization
                 |
          OCSF Validation
                 |
          Routing Manager
                 |
         Routing Decision
                 |
        +--------+--------+
        |                 |
   Local Storage    Output Manager
                          |
                +---------+---------+
                |         |         |
             Splunk     Wazuh    Graylog
```

Only events that pass OCSF validation are eligible
for storage and forwarding.

The routing manager determines which destinations
receive each validated event.

## Core Components

| Component | Location | Responsibility |
| --- | --- | --- |
| Main Application | `src/secbridge.py` | Coordinate event processing |
| Configuration Loader | `src/config_loader.py` | Load configuration settings |
| Input Manager | `src/inputs/manager.py` | Manage concurrent log collection |
| Log Reader | `src/inputs/log_reader.py` | Monitor log files |
| Mapper Registry | `src/ocsf/mappers/registry.py` | Select event mappers |
| OCSF Mappers | `src/ocsf/mappers/` | Normalize security events |
| OCSF Validator | `src/ocsf/validator.py` | Validate normalized events |
| Routing Manager | `src/routing/manager.py` | Determine event destinations |
| Routing Rules | `src/routing/rules.py` | Define and validate rules |
| Routing Filters | `src/routing/filters.py` | Evaluate matching conditions |
| Output Manager | `src/outputs/manager.py` | Forward events to selected destinations |

## Source Directory Structure

```text
src/
├── secbridge.py
├── config_loader.py
├── inputs/
│   ├── manager.py
│   ├── log_reader.py
│   ├── suricata.py
│   ├── zeek.py
│   └── syslog.py
├── ocsf/
│   ├── validator.py
│   └── mappers/
│       ├── registry.py
│       ├── suricata/
│       ├── zeek/
│       └── syslog/
├── routing/
│   ├── manager.py
│   ├── rules.py
│   └── filters.py
└── outputs/
    ├── manager.py
    ├── splunk.py
    ├── wazuh.py
    └── graylog.py
```

## Application Startup

During startup, SecBridge:

1. Loads the YAML configuration.
2. Checks required OCSF resources.
3. Initializes and validates routing rules.
4. Configures local storage.
5. Initializes enabled output destinations.
6. Starts input collection workers.

See [Configuration](configuration.html) for supported
settings and configuration loading behavior.

## Input Collection

The input manager uses worker threads to monitor
enabled log sources concurrently.

| Source | Supported Events |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

The shared log reader handles newly appended entries,
log rotation, file truncation, and incomplete lines.

Existing files are initially read from the end.
Historical events are not automatically replayed.

Remote Syslog events can be collected through an
Rsyslog receiver that writes incoming messages
to a monitored log file.

### Event Queue

| Property | Implementation |
| --- | --- |
| Queue type | Thread-safe, in-memory queue |
| Maximum capacity | 1,000 events |
| Input collection | Concurrent |
| Event processing | Sequential |
| Persistent queue | No |

See [Inputs](inputs.html) for source-specific setup.

## OCSF Normalization

The mapper registry selects a normalization function
using the original source and event type.

| Source | Event Type | OCSF Class | Class UID |
| --- | --- | --- | --- |
| Suricata | Alert | Detection Finding | 2004 |
| Suricata | Flow | Network Activity | 4001 |
| Suricata | DNS | DNS Activity | 4003 |
| Zeek | Connection | Network Activity | 4001 |
| Zeek | DNS | DNS Activity | 4003 |
| Zeek | HTTP | HTTP Activity | 4002 |
| Syslog | Authentication | Authentication | 3002 |
| Syslog | Sudo | Base Event | 0 |
| Syslog | System | Base Event | 0 |

Normalized events use a common OCSF representation
regardless of their original log format.

## OCSF Validation

Each normalized event is validated using the
official OCSF toolkit and compiled schema.

| Resource | Version |
| --- | --- |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |

Validation runs through a separate subprocess
for each event with a timeout.

Events that fail validation are skipped before
routing, storage, or forwarding.

Required resources are prepared by
`scripts/setup_ocsf.sh`.

## Routing Manager

The routing manager evaluates the original event
after its normalized representation passes validation.

Routing decisions use three supported filters.

| Filter | Purpose |
| --- | --- |
| `source` | Match the input source |
| `event_type` | Match the original log classification |
| `regex` | Match patterns within the original event |

The routing manager returns the selected SIEM
destinations and local storage decision.

- All matching rules contribute destinations.
- Duplicate destinations are removed.
- Any matching rule can request local storage.
- Global output and storage settings take precedence.
- Unmatched events follow the default routing rule.

When routing is disabled, validated events are
forwarded to all enabled outputs and stored
according to the global storage configuration.

See [Routing](routing.html) for configuration
examples and routing priority.

## Local Storage

Selected OCSF events are appended to a JSONL file.

The default storage location is:

```text
data/normalized.jsonl
```

Local storage operates independently of SIEM
forwarding and does not provide automatic replay.

## Output Manager

The output manager forwards normalized events
to selected, globally enabled destinations.

| Destination | Integration Method |
| --- | --- |
| [Splunk](splunk.html) | HTTP Event Collector |
| [Wazuh](wazuh.html) | JSONL file collection |
| [Graylog](graylog.html) | GELF over UDP |

Output handlers are called sequentially in their
configuration order.

A forwarding error in one handler does not prevent
attempts to send the event to remaining destinations.

See [Outputs](outputs.html) for integration requirements.

## Error Handling

| Condition | Behavior |
| --- | --- |
| Invalid routing configuration | Startup is prevented |
| Missing OCSF resources | Startup is prevented |
| Unsupported event | Event is skipped |
| Normalization error | Event is skipped |
| Validation failure or timeout | Event is skipped |
| Local storage error | Forwarding can continue |
| Output handler error | Remaining outputs are attempted |

## Current Limitations

- Event queues are stored in memory.
- Queued events may be lost during shutdown.
- Automatic delivery retries are not implemented.
- Validation requires a subprocess for each event.
- Output forwarding is sequential.
- Automatic storage retention and rotation are not implemented.
- Graylog UDP forwarding has no delivery confirmation.
- Production-scale performance has not been established.

## Related Documentation

- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Routing](routing.html)
- [Outputs](outputs.html)
- [Development](development.html)
- [OCSF Schema](https://github.com/ocsf/ocsf-schema)
