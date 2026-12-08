
---
title: Architecture
layout: default
---

# Architecture

SecBridge uses a modular architecture that separates
log collection, normalization, validation, storage,
and event forwarding.

This design allows new inputs and outputs to be added
without redesigning the entire connector.

Each layer has a specific responsibility, making
the application easier to maintain, test, and extend.

## Design Principles

SecBridge is designed around the following principles:

- Modularity.
- Separation of responsibilities.
- Standardized security event formatting.
- Configuration-driven operation.
- Independent input and output integrations.
- Validation before storage or forwarding.
- Extensibility for future security tools and SIEM platforms.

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
          +--------------+--------------+--------------+
          |              |              |              |
     Local Storage     Splunk         Wazuh         Graylog
```

Only events that pass OCSF validation are stored
or forwarded to enabled destinations.

## Core Components

| Component | Location | Purpose |
| --- | --- | --- |
| Main Application | `src/secbridge.py` | Controls the connector and event processing |
| Configuration Loader | `src/config_loader.py` | Loads YAML configuration settings |
| Inputs | `src/inputs/` | Collects security logs |
| OCSF | `src/ocsf/` | Normalizes and validates events |
| Outputs | `src/outputs/` | Forwards normalized events |
| Configuration | `config/` | Stores connector settings |
| OCSF Resources | `ocsf/` | Contains downloaded schema and validation toolkit resources |
| Scripts | `scripts/` | Provides setup and configuration utilities |
| Tests | `tests/` | Verifies connector functionality |
| Data | `data/` | Stores normalized events locally |
| Documentation | `docs/` | Contains project documentation |

## Application Lifecycle

The main application coordinates the different
components throughout the connector's lifecycle.

### Startup

When SecBridge starts, it performs the following tasks:

1. Loads the selected configuration file.
2. Checks required OCSF resources.
3. Prepares local storage if enabled.
4. Initializes enabled output destinations.
5. Starts the input manager.
6. Begins processing incoming events.

### Event Processing

For each incoming event, SecBridge:

1. Retrieves the event from the shared queue.
2. Identifies the input source and event type.
3. Selects the appropriate mapping function.
4. Converts the event into OCSF format.
5. Validates the normalized event.
6. Stores the event locally if enabled.
7. Forwards the event to enabled outputs.

Unsupported events or events that fail validation
are not forwarded.

### Shutdown

When the user presses Ctrl+C, SecBridge initiates
its shutdown process.

The input manager signals its worker threads to stop
and attempts to join them before exiting.

Events remaining in memory are not guaranteed to
be processed before shutdown.

## Input Layer

The input layer collects raw security logs from
enabled sources.

Supported inputs include:

- Suricata.
- Zeek.
- Syslog.

Each input is responsible for reading and interpreting
its supported source format before passing events
to the normalization layer.

### Input Manager

The input manager coordinates enabled log sources.

Separate worker threads monitor configured sources
or log files, allowing multiple inputs to be
collected concurrently.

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

This separates log collection from event
normalization and forwarding.

### Event Queue

SecBridge uses an in-memory queue with a maximum
capacity of 1,000 events.

The queue temporarily holds incoming events
until the main application processes them.

A bounded queue limits the number of events
waiting in memory.

However, the queue is not persistent.

Events remaining in the queue may be lost
if the application or system unexpectedly stops.

### Log Reader

The shared log reader monitors files for new entries.

Its responsibilities include:

- Reading newly appended log entries.
- Handling log rotation.
- Detecting file truncation.
- Waiting for complete log lines.
- Monitoring files for additional activity.

Existing log files are initially read from the end
rather than replaying previously recorded events.

This allows SecBridge to focus on newly generated
security events.

Malformed or unsupported entries are skipped
during input processing.

For setup instructions, see [Inputs](inputs.html).

## OCSF Normalization

The Open Cybersecurity Schema Framework (OCSF)
provides a standardized structure for cybersecurity
events.

SecBridge uses dedicated mapping functions to convert
supported raw events into OCSF 1.7.0.

Normalization allows events from different security
tools to use a common structure before being
stored or forwarded.

### Mapper Registry

The mapper registry connects supported input
sources and event types to their corresponding
mapping functions.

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

For example, a Suricata flow event is processed
by the Suricata flow mapping function, while
a Zeek DNS event is processed by the Zeek
DNS mapping function.

New mappings can be introduced by implementing
the required mapping function and registering
it with the mapper registry.

### Supported Event Mappings

| Input | Event Type | OCSF Class | Class UID |
| --- | --- | --- | --- |
| Suricata | Flow | Network Activity | 4001 |
| Suricata | Alert | Detection Finding | 2004 |
| Suricata | DNS | DNS Activity | 4003 |
| Zeek | Connection | Network Activity | 4001 |
| Zeek | DNS | DNS Activity | 4003 |
| Zeek | HTTP | HTTP Activity | 4002 |
| Syslog | Authentication | Authentication | 3002 |
| Syslog | Sudo | Base Event | 0 |
| Syslog | System | Base Event | 0 |

SecBridge currently supports nine event mappings
across three security log sources.

### Standardized Event Fields

Normalized events contain standardized fields
such as:

| Field | Purpose |
| --- | --- |
| `time` | Event timestamp |
| `category_uid` | OCSF event category identifier |
| `class_uid` | OCSF event class identifier |
| `activity_id` | Activity associated with the event |
| `type_uid` | Identifier representing the event class and activity |
| `severity_id` | Event severity |
| `metadata` | Product and OCSF version information |

Depending on the event type, additional fields
may include:

- Source and destination IP addresses.
- Source and destination ports.
- Network protocol information.
- DNS queries and responses.
- HTTP requests and responses.
- Authentication status.
- User information.
- Detection finding information.
- Original log data.

The available fields depend on the information
provided by the original security log.

### Base Event Mappings

Syslog sudo and general system events currently
use the OCSF Base Event class.

These mappings provide basic normalization
while preserving relevant original event information.

More specialized OCSF mappings may be introduced
as Syslog support expands.

## OCSF Validation

After normalization, SecBridge validates each event
using the official OCSF toolkit.

| Component | Version |
| --- | --- |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |

### OCSF Resources

The automated setup script downloads and prepares
the required OCSF resources.

The compiled schema is located at:

```text
ocsf/ocsf-schema-1.7.0.json
```

The Linux AMD64 validation toolkit is located at:

```text
ocsf/toolkit/ocsf-toolkit_v0.9.0_linux_amd64/ocsf-toolkit
```

These resources are prepared by:

```bash
bash scripts/setup_ocsf.sh
```

### Validation Process

The Python validator communicates with the OCSF
toolkit through a subprocess.

The normalized event is serialized as JSON
and passed to the toolkit through standard input.

```text
Normalized Event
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

The toolkit checks whether the normalized event
conforms to the compiled OCSF schema.

Validation is currently performed individually
for each event.

A timeout is used to prevent a validation
subprocess from waiting indefinitely.

### Validation Results

If validation succeeds:

- The event continues to local storage if enabled.
- The event is forwarded to enabled outputs.

If validation fails:

- The event is skipped.
- The event is not stored as a validated event.
- The event is not forwarded to SIEM destinations.

If the validator encounters an error or timeout,
the event does not continue through the pipeline.

OCSF validation confirms schema conformance.
It does not guarantee that every value accurately
represents the original security activity.

## Local Storage

SecBridge can optionally store validated events
in a local JSONL file.

JSONL stores one JSON object per line, allowing
events to be appended and processed individually.

The default storage location is:

```text
data/normalized.jsonl
```

Validated events are appended to the configured
file rather than replacing previously stored events.

When creating a new storage file, SecBridge uses
restrictive file permissions to limit access.

Existing files and directories must also have
appropriate permissions.

Local storage can be enabled or disabled through
the configuration file.

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Local storage operates independently of the
configured SIEM outputs.

SecBridge can:

- Store events locally without forwarding them.
- Forward events without storing them locally.
- Store and forward events simultaneously.

Automatic log retention and storage rotation
are not currently implemented.

## Output Layer

The output layer forwards validated OCSF events
to enabled destinations.

### Output Manager

The output manager handles destination initialization
and event forwarding.

Multiple outputs can be enabled at the same time.

Each validated event is passed sequentially
to the enabled output integrations.

```text
Validated OCSF Event
          |
    Output Manager
          |
          +----> Splunk
          |
          +----> Wazuh
          |
          +----> Graylog
```

Each integration is responsible for converting
the normalized event into the transport format
required by its destination.

The underlying OCSF event remains the common
security event format.

### Supported Output Methods

| Destination | Method | Description |
| --- | --- | --- |
| Splunk | HTTP Event Collector (HEC) | Sends OCSF events using HTTP requests |
| Wazuh | JSONL file | Writes events to a file monitored by a Wazuh log collector |
| Graylog | GELF over UDP | Sends OCSF events inside GELF messages |

### Splunk Integration

The Splunk output wraps the normalized OCSF
event inside an HEC-compatible JSON payload.

Authentication is performed using an HEC token
provided through an environment variable.

Certificate verification can be configured
and is enabled by default.

### Wazuh Integration

The Wazuh output writes normalized OCSF events
to a separate JSONL file.

A configured Wazuh agent or manager log collector
monitors this file and collects newly appended events.

SecBridge does not communicate directly with
the Wazuh indexer during normal event forwarding.

### Graylog Integration

The Graylog output wraps normalized OCSF events
inside GELF messages and sends them over UDP.

The integration supports configurable compression
and message chunking.

UDP does not provide delivery confirmation,
and the current Graylog transport is not encrypted.

### Output Error Handling

Each output integration is handled independently.

If one destination encounters an error, the
output manager attempts to continue forwarding
to the remaining destinations.

Automatic retries and persistent delivery queues
are not currently implemented.

Successful forwarding does not necessarily
guarantee that an event has been indexed
by the receiving SIEM.

For setup instructions, see [Outputs](outputs.html).

## Configuration

SecBridge uses a YAML configuration file to control:

- Enabled inputs.
- Input log locations.
- Local storage settings.
- Enabled outputs.
- Destination connection settings.
- Certificate verification settings.
- Environment variable names for credentials.

This allows users to modify supported integrations
without changing the Python source code.

### Configuration Selection

The example configuration is located at:

```text
config/config.example.yaml
```

The local configuration is normally located at:

```text
config/config.yaml
```

SecBridge uses the local configuration when
available and otherwise falls back to the
example configuration.

A specific configuration file can also be
provided using the command-line argument:

```bash
python src/secbridge.py --config config/config.yaml
```

### Path Resolution

Relative paths in the configuration are resolved
relative to the SecBridge project directory.

Absolute paths can also be used for log sources
and output locations outside the project.

### Credentials

Sensitive credentials, such as the Splunk HEC
token, are provided through environment variables
rather than being stored directly in the YAML
configuration file.

For more information, see
[Configuration](configuration.html).

## Remote Syslog Architecture

SecBridge supports collecting remote Syslog
events through an Rsyslog receiver.

Remote machines forward their logs to the
receiver using standard TCP or mutual TLS.

```text
Remote Linux Machine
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
   OCSF Normalization
        |
    OCSF Validation
        |
   Enabled Destinations
```

Rsyslog handles the network communication
and writes received events to a local log file.

SecBridge monitors the resulting file through
its existing Syslog input.

This separates network transport from
event normalization and forwarding.

### Transport Methods

| Transport | Default Port | Description |
| --- | --- | --- |
| TCP | 5514 | Standard remote Syslog forwarding |
| Mutual TLS | 6514 | Encrypted and mutually authenticated forwarding |

Mutual TLS uses certificates to authenticate
both the sender and receiver.

For setup and certificate enrollment instructions,
see [Scripts](scripts.html).

## Error Handling

SecBridge includes error handling at different
stages of the event processing pipeline.

| Failure | Behavior |
| --- | --- |
| Malformed input | Invalid entries are skipped |
| Unsupported event type | Event is not normalized |
| Mapping error | Affected event is skipped |
| OCSF validation failure | Event is not stored or forwarded |
| Validation timeout | Event is not stored or forwarded |
| Local storage error | Error is reported and forwarding can continue |
| Output error | Remaining outputs are attempted |

These mechanisms help prevent individual event
processing failures from unnecessarily interrupting
the entire connector.

However, startup errors, missing required resources,
or unexpected application failures may prevent
SecBridge from running.

## Security Considerations

The current architecture includes several
security-related mechanisms:

- OCSF validation before storage and forwarding.
- Environment variables for Splunk HEC credentials.
- Restrictive permissions when creating event files.
- Configurable certificate verification.
- Mutual TLS support for remote Syslog collection.
- Support for running without root privileges.

These mechanisms provide a foundation for
security-conscious operation.

They do not represent a complete security
hardening implementation.

Additional security improvements are planned
for future development.

## Current Limitations

- OCSF validation is performed individually for each event.
- Each validation requires a toolkit subprocess.
- Only supported input formats and event types are processed.
- Existing log files are initially read from the end.
- Event queues are stored in memory.
- Persistent event queues are not implemented.
- Automatic delivery retries are not implemented.
- Output forwarding is performed sequentially.
- Slow output destinations may reduce processing throughput.
- Automatic local storage retention is not implemented.
- Successful forwarding does not guarantee SIEM indexing.
- Graylog forwarding uses unencrypted UDP without delivery confirmation.
- Windows and macOS support has not been verified.
- Production-scale performance has not been established.

For planned improvements, see
[Development](development.html).

## Additional Resources

- [OCSF Website](https://ocsf.io/)
- [OCSF Schema Repository](https://github.com/ocsf/ocsf-schema)
- [OCSF Toolkit Repository](https://github.com/ocsf/ocsf-toolkit)
