
# SecBridge Testing

## Overview

This directory contains automated tests for SecBridge's
log collection, OCSF normalization, configuration,
and input management.

Automated tests use simulated events and do not require
Suricata, Zeek, Rsyslog, or Splunk to be running.

## Setup

From the SecBridge project directory:

```bash
./scripts/setup_ocsf.sh
source .venv/bin/activate
```

## Run All Tests

```bash
python -m pytest -v
```

## Available Tests

| Test File | Description |
|-----------|-------------|
| `test_config.py` | Configuration loading and validation. |
| `test_input_manager.py` | Input management and concurrent log collection. |
| `test_log_reader.py` | Log reading and rotation handling. |
| `test_mapper_registry.py` | Event routing to OCSF mappers. |
| `test_ocsf_compliance.py` | Official OCSF schema validation. |
| `test_suricata.py` | Suricata event normalization. |
| `test_syslog.py` | Syslog parsing and normalization. |
| `test_zeek.py` | Zeek parsing and normalization. |
| `test_output_manager.py` | Output management, multiple destinations, and failure handling. |


## Run Individual Tests

Example:

```bash
python -m pytest tests/test_suricata.py -v
```

## Testing Utilities

| Utility | Description |
|---------|-------------|
| `utilities/validate_live_events.py` | Validates real Suricata events against the official OCSF schema. |

## Notes

- Tests use the official OCSF Schema 1.7.0 and Toolkit.
- Passing tests confirms compliance for the tested events.
- Live forwarding, mutual TLS, and SIEM delivery are tested separately.
- Detailed testing instructions will be available on the documentation website.
