# Tests

This folder contains automated tests used to verify that
SecBridge works correctly.

## What We Test

- Log collection and processing
- OCSF normalization and validation
- Configuration handling
- Local event storage
- Splunk, Wazuh, and Graylog outputs
- Error handling

## Running the Tests

From the main SecBridge directory, activate the virtual
environment and run:

```bash
source .venv/bin/activate
python -m pytest -v
```

Make sure the required dependencies and OCSF validation
toolkit are installed before running the tests.

## Documentation

Detailed testing procedures, results, and live integration
examples will be available on the SecBridge documentation
website.
