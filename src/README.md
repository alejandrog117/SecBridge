# Source Code

This directory contains the SecBridge event processing
pipeline, including collection, normalization, validation,
routing, storage, and SIEM forwarding.

## Structure

| File or Directory | Responsibility |
| --- | --- |
| `inputs/` | Collect Suricata, Zeek, and Syslog events |
| `ocsf/` | Normalize and validate OCSF events |
| `routing/` | Evaluate filters and determine destinations |
| `outputs/` | Forward events to Splunk, Wazuh, and Graylog |
| `config_loader.py` | Load configuration settings |
| `secbridge.py` | Coordinate event processing and local storage |

## Event Processing

1. Collect events from enabled inputs.
2. Normalize events into OCSF.
3. Validate normalized events.
4. Evaluate configured routing rules.
5. Store selected events locally.
6. Forward events to selected SIEM destinations.

## Routing Components

| Module | Responsibility |
| --- | --- |
| `routing/filters.py` | Source, event type, and regex filtering |
| `routing/rules.py` | Routing rule definition and validation |
| `routing/manager.py` | Destination selection and storage decisions |

## Documentation

- [Architecture](../docs/architecture.md)
- [Configuration](../docs/configuration.md)
- [Routing](../docs/routing.md)
- [Development](../docs/development.md)
