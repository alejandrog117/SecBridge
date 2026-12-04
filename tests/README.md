
# SecBridge Testing

## Overview

This directory contains automated tests for SecBridge's
log collection, OCSF normalization, configuration,
and input management functionality.

The tests use simulated events and do not require
Suricata, Zeek, Rsyslog, or Splunk to be running.

## Requirements

- Linux
- Python 3
- SecBridge repository
- Python dependencies
- OCSF Schema 1.7.0
- Official OCSF Toolkit

## Setup

From the SecBridge project directory, run:

```bash
./scripts/setup_ocsf.sh
source .venv/bin/activate
```

The setup script installs Python dependencies,
prepares the OCSF schema and toolkit, and runs
the official OCSF compliance tests.

## Run All Tests

```bash
python -m pytest -v
```

## Run Individual Tests

| Test File | Purpose |
|-----------|---------|
| test_secbridge.py | Suricata event normalization |
| test_zeek.py | Zeek event normalization |
| test_syslog.py | Syslog parsing and normalization |
| test_log_reader.py | Shared log reader functionality |
| test_input_manager.py | Concurrent input processing |
| test_mapper_registry.py | Event mapper selection |
| test_ocsf_compliance.py | Official OCSF schema validation |

Example:

```bash
python -m pytest tests/test_syslog.py -v
```

## Supported Events

| Source | Event | OCSF Class UID |
|--------|-------|----------------|
| Suricata | Flow | 4001 |
| Suricata | Alert | 2004 |
| Suricata | DNS | 4003 |
| Zeek | Connection | 4001 |
| Zeek | HTTP | 4002 |
| Zeek | DNS | 4003 |
| Syslog | Authentication | 3002 |
| Syslog | Sudo | 0 |
| Syslog | System | 0 |

## Understanding Results

- PASSED: The test completed successfully.
- FAILED: The test did not meet its expected result.
- ERROR: A problem prevented the test from running.

## Validation

SecBridge uses the official OCSF Toolkit and OCSF
Schema 1.7.0 to validate normalized sample events.

Passing these tests confirms compliance for the tested
events, not every possible input.

Live network forwarding, mutual TLS authentication,
and SIEM delivery are tested separately.


## Testing Utilities

The `utilities/` directory contains optional tools for
testing SecBridge using real security logs.

| Utility | Description |
|---------|-------------|
| `validate_live_events.py` | Validates real Suricata events against the official OCSF schema. |
