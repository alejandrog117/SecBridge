---
title: Architecture
layout: default
---

# Architecture

SecBridge uses a modular architecture that separates
log collection, normalization, validation, storage,
and event forwarding.

This separation allows new inputs and outputs to be
added without redesigning the entire connector.

## Design Principles

- Modular and extensible components.
- Configuration-driven operation.
- Standardized security event formatting.
- Validation before storage or forwarding.
- Independent input and output integrations.

## Data Flow

```text
Suricata       Zeek       Syslog
    |            |           |
    +------------+-----------+
                 |
           Input Manager
                 |
            Event Queue
                 |
           Mapper Registry
                 |
         OCSF Normalization
                 |
           OCSF Validation
                 |
          Validation Passed?
            /          \
          No            Yes
          |              |
     Skip Event    Valid OCSF Event
                         |
                  Local Storage
                    (Optional)
                         |
                   Output Manager
                         |
              +----------+----------+
              |          |          |
           Splunk      Wazuh     Graylog
```

Only events that pass OCSF validation are stored
or forwarded to enabled destinations.

Local storage is optional and is not required
for SIEM forwarding.

## Core Components

| Component | Location | Responsibility |
| --- | --- | --- |
| Main Application | `src/secbridge.py` | Coordinates event processing |
| Configuration Loader | `src/config_loader.py` | Loads YAML configuration |
| Input Manager | `src/inputs/manager.py` | Coordinates enabled inputs |
| Log Reader | `src/inputs/log_reader.py` | Monitors log files |
| Input Modules | `src/inputs/` | Reads and interprets raw logs |
| Mapper Registry | `src/ocsf/mappers/registry.py` | Selects mapping functions |
| OCSF Mappers | `src/ocsf/mappers/` | Normalizes raw events |
| OCSF Validator | `src/ocsf/validator.py` | Validates normalized events |
| Output Manager | `src/outputs/manager.py` | Coordinates enabled outputs |
| Output Modules | `src/outputs/` | Handles destination-specific forwarding |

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
│       │   ├── alert.py
│       │   ├── dns.py
│       │   └── flow.py
│       ├── zeek/
│       │   ├── conn.py
│       │   ├── dns.py
│       │   └── http.py
│       └── syslog/
│           ├── authentication.py
│           ├── sudo.py
│           └── system.py
└── outputs/
    ├── manager.py
    ├── splunk.py
    ├── wazuh.py
    └── graylog.py
```

## Application Lifecycle

### Startup

When SecBridge starts, it:

1. Loads the selected YAML configuration.
2. Checks required OCSF resources.
3. Prepares local storage if enabled.
4. Initializes enabled outputs.
5. Starts the input manager.
6. Begins processing incoming events.

### Event Processing

For each incoming event, SecBridge:

1. Retrieves the event from the shared queue.
2. Identifies the input source and event type.
3. Selects the appropriate OCSF mapper.
4. Normalizes the event.
5. Validates the normalized event.
6. Writes the event to local storage if enabled.
7. Forwards the event to enabled outputs.

Unsupported events and events that fail validation
are skipped.

### Shutdown

When the user presses Ctrl+C, the input manager
signals its worker threads to stop and attempts
to join them before exiting.

Events remaining in memory are not guaranteed
to be processed before shutdown.

## Input Layer

The input layer collects security logs from
Suricata, Zeek, and Syslog.

### Input Manager

Separate worker threads monitor configured sources
or log files concurrently.

Incoming events are placed into a shared,
thread-safe queue.

```text
Suricata Worker ----+
                    |
Zeek Worker --------+----> Event Queue
                    |           |
Syslog Worker ------+           |
                                v
                         Main Application
```

This separates log collection from normalization,
validation, and forwarding.

### Event Queue

| Property | Implementation |
| --- | --- |
| Queue type | Thread-safe, in-memory queue |
| Maximum capacity | 1,000 events |
| Input collection | Concurrent |
| Event processing | Sequential |
| Persistent storage | Not implemented |

The bounded queue limits the number of events
waiting in memory.

Events remaining in the queue may be lost if
SecBridge or the system unexpectedly stops.

### Log Reader

The shared log reader is responsible for:

- Reading newly appended log entries.
- Handling log rotation.
- Detecting file truncation.
- Waiting for complete log lines.
- Monitoring files for new activity.

Existing log files are initially read from the end.

SecBridge does not automatically replay historical
events from existing input files.

Malformed and unsupported entries are skipped.

See [Inputs](inputs.html) for supported sources
and configuration instructions.

## OCSF Normalization

SecBridge uses the Open Cybersecurity Schema
Framework (OCSF) to convert supported security
events into a standardized format.

### Mapper Registry

The mapper registry associates input sources and
event types with their corresponding mapping
functions.

```text
Raw Event
    |
Input Source + Event Type
    |
Mapper Registry
    |
Mapping Function
    |
Normalized OCSF Event
```

SecBridge currently supports nine event mappings
across Suricata, Zeek, and Syslog.

New mappings can be introduced by implementing
a mapping function and registering it with
the mapper registry.

See [Inputs](inputs.html) for the complete list
of supported event mappings.

### Standardized Fields

| Field | Purpose |
| --- | --- |
| `time` | Event timestamp |
| `category_uid` | Event category identifier |
| `class_uid` | Event class identifier |
| `activity_id` | Activity identifier |
| `type_uid` | Event type identifier |
| `severity_id` | Event severity |
| `metadata` | Product and OCSF version information |

Additional fields depend on the event type and
information available in the original log.

Syslog sudo and general system events currently
use the OCSF Base Event class.

## OCSF Validation

SecBridge validates normalized events using
the official OCSF toolkit.

| Component | Version |
| --- | --- |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |

### Validation Process

```text
Normalized OCSF Event
          |
    Python Validator
          |
    JSON Standard Input
          |
OCSF Toolkit + Compiled Schema
          |
    Validation Result
          |
      Pass or Fail
```

The Python validator communicates with the toolkit
through a subprocess.

Validation is performed individually for each event.
A timeout prevents the subprocess from waiting
indefinitely.

If validation succeeds, the event continues
to enabled storage and output destinations.

If validation fails or encounters an error,
the event is skipped.

OCSF validation confirms schema conformance.
It does not guarantee the accuracy of every
value in the normalized event.

The required schema and toolkit resources are
prepared by `scripts/setup_ocsf.sh`.

See [Scripts](scripts.html) for setup instructions.

## Local Storage

SecBridge optionally appends validated events
to a JSONL file.

The example configuration uses:

```text
data/normalized.jsonl
```

Each line contains one normalized JSON event.

Local storage operates independently of SIEM outputs.
SecBridge can store events, forward events, or
perform both operations simultaneously.

Stored events are not automatically replayed
when an output is enabled.

Local storage is not a persistent delivery queue.

See [Configuration](configuration.html) and
[Outputs](outputs.html) for storage settings.

## Output Layer

The output manager coordinates enabled destinations
and passes each validated event to their respective
output handlers.

| Destination | Transport |
| --- | --- |
| Splunk | HTTP Event Collector |
| Wazuh | JSONL file monitored by a log collector |
| Graylog | GELF over UDP |

Each handler converts the normalized event into
the format required by its destination.

The underlying OCSF event remains the common
security event format.

### Output Routing

- Multiple outputs can be enabled simultaneously.
- Each validated event is passed to all enabled outputs.
- Outputs are processed sequentially in configuration order.
- Destination-specific event filtering is not implemented.
- Configurable output priorities are not implemented.

If an output encounters an error, the output
manager attempts the remaining destinations.

Slow destinations may reduce overall processing
throughput.

Successful forwarding does not guarantee that
the receiving SIEM has indexed the event.

For destination-specific setup instructions:

- [Splunk](splunk.html)
- [Wazuh](wazuh.html)
- [Graylog](graylog.html)

## Configuration

The configuration loader controls enabled inputs,
log paths, local storage, and output settings.

This allows users to modify supported integrations
without changing Python source code.

Configuration changes require restarting SecBridge.

See [Configuration](configuration.html) for
supported fields, defaults, and examples.

## Remote Syslog Architecture

Remote machines can forward Syslog messages
to an Rsyslog receiver.

```text
Remote Machine
      |
Rsyslog Sender
      |
 TCP or mTLS
      |
Rsyslog Receiver
      |
/var/log/secbridge/remote.log
      |
SecBridge Syslog Input
      |
Normal Event Processing
```

Rsyslog handles network communication and writes
received messages to a local file.

SecBridge monitors that file through its existing
Syslog input.

| Transport | Default Port |
| --- | --- |
| TCP | 5514 |
| Mutual TLS | 6514 |

Mutual TLS provides encryption and mutual
certificate-based authentication.

See [Scripts](scripts.html) for receiver,
sender, and certificate enrollment instructions.

## Error Handling

| Failure | Behavior |
| --- | --- |
| Malformed input | Entry is skipped |
| Unsupported event | Event is skipped |
| Mapping error | Affected event is skipped |
| Validation failure | Event is not stored or forwarded |
| Validation timeout | Event is not stored or forwarded |
| Local storage error | Error is reported and forwarding can continue |
| Output error | Remaining outputs are attempted |
| Missing required resources | Application startup is prevented |

Unexpected application failures may still
interrupt connector operation.

## Security Considerations

The current architecture includes:

- OCSF validation before storage and forwarding.
- Environment variables for Splunk credentials.
- Restrictive permissions for event files.
- Configurable Splunk certificate verification.
- Mutual TLS support for remote Syslog.
- Support for running without root privileges.

These mechanisms do not represent a complete
security hardening implementation.

## Current Limitations

- Validation requires an individual toolkit subprocess
  for each event.
- Event queues are stored in memory.
- Persistent delivery queues are not implemented.
- Automatic delivery retries are not implemented.
- Output forwarding is sequential.
- Destination-specific filtering is not implemented.
- Automatic storage retention and rotation are not implemented.
- Graylog uses unencrypted UDP without delivery confirmation.
- Windows and macOS support has not been verified.
- Production-scale performance has not been established.

See [Development](development.html) for planned
improvements.

## Additional Resources

- [OCSF Website](https://ocsf.io/)
- [OCSF Schema Repository](https://github.com/ocsf/ocsf-schema)
- [OCSF Toolkit Repository](https://github.com/ocsf/ocsf-toolkit)
