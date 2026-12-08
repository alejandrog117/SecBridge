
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

## Data Flow

```text
Suricata       Zeek       Syslog
    |            |           |
    +------------+-----------+
                 |
           Input Manager
                 |
        OCSF Normalization
                 |
         OCSF Validation
                 |
        Valid OCSF Events
                 |
    +------------+-----------+------------+
    |            |           |            |
Local Storage  Splunk      Wazuh       Graylog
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
| Scripts | `scripts/` | Provides setup and configuration utilities |
| Tests | `tests/` | Verifies connector functionality |
| Data | `data/` | Stores normalized events locally |

## Input Layer

The input layer collects raw security logs from
enabled sources.

The input manager uses separate worker threads
to monitor configured log sources and places
incoming events into a shared queue.

Supported inputs include:

- Suricata
- Zeek
- Syslog

The log reader monitors files for new entries
and handles log rotation and truncation.

Existing log files are initially read from the end
rather than replaying previously recorded events.

For setup instructions, see [Inputs](inputs.html).

## OCSF Normalization

The Open Cybersecurity Schema Framework (OCSF)
provides a standardized structure for cybersecurity
events.

SecBridge uses dedicated mapping functions to convert
supported raw events into OCSF 1.7.0.

The mapper registry selects the appropriate mapping
function based on the input source and event type.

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

Normalized events contain standardized fields such
as timestamps, class identifiers, activity identifiers,
and source metadata.

Additional fields depend on the event type and
information available in the original log.

## OCSF Validation

After normalization, SecBridge validates each event
using the official OCSF toolkit.

| Component | Version |
| --- | --- |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |

The validation process checks whether normalized
events conform to the compiled OCSF schema.

If validation fails, the event is skipped.

If validation succeeds, the event continues to
local storage and enabled outputs.

## Local Storage

SecBridge can optionally store validated events
in a local JSONL file.

JSONL stores one JSON object per line, allowing
events to be appended and processed individually.

The default storage location is:

```text
data/normalized.jsonl
```

Local storage can be enabled or disabled through
the configuration file.

## Output Layer

The output layer forwards validated OCSF events
to enabled destinations.

The output manager handles destination initialization
and event forwarding.

| Destination | Method |
| --- | --- |
| Splunk | HTTP Event Collector (HEC) |
| Wazuh | JSONL file monitored by a Wazuh log collector |
| Graylog | GELF over UDP |

Multiple outputs can be enabled at the same time.

Each validated event is sent to all enabled outputs.
If one destination encounters an error, the output
manager attempts to continue forwarding to the
remaining destinations.

For setup instructions, see [Outputs](outputs.html).

## Configuration

SecBridge uses a YAML configuration file to control:

- Enabled inputs.
- Input log locations.
- Local storage settings.
- Enabled outputs.
- Destination connection settings.
- Certificate verification settings.

This allows users to modify supported integrations
without changing the Python source code.

For more information, see
[Configuration](configuration.html).

## Current Limitations

- OCSF validation is performed individually for each event.
- Only supported input formats and event types are processed.
- Persistent event queues and automatic delivery retries
  are not currently implemented.
- Successful forwarding does not guarantee SIEM indexing.
- Graylog forwarding uses UDP without delivery confirmation.
- Windows and macOS support has not been verified.

For planned improvements, see
[Development](development.html).

## Additional Resources

- [OCSF Website](https://ocsf.io/)
- [OCSF Schema Repository](https://github.com/ocsf/ocsf-schema)
- [OCSF Toolkit Repository](https://github.com/ocsf/ocsf-toolkit)
