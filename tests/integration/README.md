# SecBridge Integration Tests

## Overview

These tests verify that SecBridge can normalize, validate,
and forward events to Splunk, Wazuh, and Graylog.

## Requirements

- Configured SecBridge environment
- Running and configured SIEM
- Valid SIEM credentials
- Network connectivity

## Running the Tests

Run the following commands from the project root.

### Splunk

```bash
bash tests/integration/test_splunk.sh
```

Requires a configured HEC token and management API access.

### Wazuh

```bash
bash tests/integration/test_wazuh.sh
```

Requires a monitored JSONL file and enabled archive indexing.

### Graylog

```bash
bash tests/integration/test_graylog.sh
```

Requires a running GELF UDP input and API access.

## Test Process

Each script automatically:

1. Creates a temporary test environment.
2. Generates a unique Syslog event.
3. Normalizes and validates the event against OCSF.
4. Verifies local storage and SIEM indexing.
5. Displays the test result and cleans up temporary files.

## Limitations

Tests use synthetic Syslog events and run individually.
Simultaneous forwarding has not been tested.
Test events remain in the SIEM after cleanup.

All three individual integration tests have successfully passed.
