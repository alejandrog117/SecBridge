# Tests

This directory contains automated Python tests,
OCSF compliance checks, and integration tests
for SecBridge.

## Test Coverage

- Input collection and event classification.
- Log rotation and truncation handling.
- OCSF normalization and validation.
- Configuration loading and validation.
- Source, event type, and regex filtering.
- Single and multiple destination routing.
- Conditional local storage.
- Duplicate destination prevention.
- Splunk, Wazuh, and Graylog forwarding.
- Error handling and application lifecycle.

## Structure

| Directory or File | Purpose |
| --- | --- |
| `test_*.py` | Automated Python tests |
| `integration/` | Simulated and live integration tests |
| `utilities/` | Event validation utilities |

## Running Tests

Run commands from the SecBridge project root.

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

## Code Coverage

```bash
python -m pytest tests/ -q --cov=src --cov-report=term-missing --cov-fail-under=100
```

The project requires 100% statement coverage.

## Routing Tests

```bash
python -m pytest tests/test_routing_*.py -v
```

## Integration Tests

Run the simulated routing tests without external
SIEM installations.

```bash
bash tests/integration/test_routing.sh
bash tests/integration/test_multisource_routing.sh
```

Live integration tests require configured SIEM
destinations and credentials.

See the [Integration Test Guide](integration/README.md)
for requirements and execution instructions.

## Documentation

- [Testing](../docs/testing.md)
- [Routing](../docs/routing.md)
- [Development](../docs/development.md)
