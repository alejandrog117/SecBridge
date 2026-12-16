---
title: Testing
layout: default
---

# Testing

SecBridge includes automated and integration tests
to verify log collection, OCSF normalization,
validation, storage, and event forwarding.

## Testing Overview

| Test Type | Purpose |
| --- | --- |
| Unit Testing | Verifies individual components |
| OCSF Compliance | Verifies schema conformance |
| Code Coverage | Measures tested source code |
| Integration Testing | Verifies SIEM delivery and indexing |
| Continuous Integration | Automatically runs tests through GitHub Actions |

## Prerequisites

Complete the installation instructions in
[Getting Started](getting-started.html).

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run all testing commands from the SecBridge
project directory.

## Automated Testing

SecBridge uses pytest to test its Python components.

Run the complete automated test suite:

```bash
python -m pytest -v
```

The automated Python tests do not require
live SIEM connections.

### Test Modules

| Test File | Component |
| --- | --- |
| `test_config.py` | Configuration loading |
| `test_input_manager.py` | Input management |
| `test_input_readers.py` | Input readers |
| `test_log_reader.py` | Shared log reader |
| `test_suricata.py` | Suricata processing |
| `test_zeek.py` | Zeek processing |
| `test_syslog.py` | Syslog processing |
| `test_mapper_registry.py` | Mapper selection |
| `test_ocsf_compliance.py` | OCSF compliance |
| `test_validator.py` | OCSF validation |
| `test_output_manager.py` | Output management |
| `test_splunk.py` | Splunk output |
| `test_wazuh.py` | Wazuh output |
| `test_graylog.py` | Graylog output |
| `test_secbridge.py` | Main application |
| `test_remaining_coverage.py` | Additional coverage cases |

All Python test modules are located in `tests/`.

### Run an Individual Test Module

For example, to test the Splunk output:

```bash
python -m pytest tests/test_splunk.py -v
```

## OCSF Compliance

SecBridge validates normalized events against
OCSF 1.7.0 using the official OCSF toolkit.

Run the compliance tests independently:

```bash
python -m pytest tests/test_ocsf_compliance.py -v
```

| Input | Tested Event Types |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

Compliance tests are also performed by the
OCSF setup script.

Events that fail runtime validation are not
stored or forwarded.

## Code Coverage

SecBridge uses pytest-cov to measure
statement coverage.

Run tests with coverage reporting:

```bash
python -m pytest -v --cov=src --cov-report=term-missing
```

Enforce the project's 100% statement coverage
requirement:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

The command fails if tests fail or the
coverage requirement is not met.

The report identifies source files, coverage
percentages, and uncovered lines.

## Integration Testing

Integration tests verify that SecBridge can
normalize a synthetic Syslog event and deliver
it to a configured SIEM.

Unlike automated Python tests, integration
tests require running destination platforms.

Complete the appropriate SIEM configuration
before running its integration test.

### Splunk

Complete the [Splunk Integration](splunk.html)
instructions.

Requirements:

- Enabled HTTP Event Collector.
- Valid HEC token and destination index.
- Accessible management API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_splunk.sh
```

The script prompts for:

- HEC URL.
- Management API URL.
- Username and password.
- Destination index.
- HEC token.
- Certificate verification settings.

The test verifies that the normalized event
is searchable in Splunk.

### Wazuh

Complete the [Wazuh Integration](wazuh.html)
instructions.

Requirements:

- Configured JSONL log collector.
- Enabled archive logging and indexing.
- Accessible indexer API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_wazuh.sh
```

The script prompts for:

- Indexer URL.
- Username and password.
- Monitored JSONL file path.
- Certificate verification settings.

The test verifies that the normalized event
is searchable in the Wazuh archives index.

The event does not need to generate a
Wazuh security alert.

### Graylog

Complete the [Graylog Integration](graylog.html)
instructions.

Requirements:

- Active GELF UDP input.
- Accessible Graylog API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_graylog.sh
```

The script prompts for:

- Graylog API URL.
- GELF destination address and port.
- Username and password.
- Certificate verification settings when applicable.

The test verifies that the normalized event
is searchable in Graylog.

### Integration Test Process

Each integration test generally:

1. Creates temporary test resources.
2. Configures and starts SecBridge.
3. Generates a unique synthetic Syslog event.
4. Verifies local OCSF normalization.
5. Searches the destination for the event.
6. Verifies expected OCSF fields.
7. Cleans up temporary test resources.

Successfully indexed test events may remain
in the destination.

Use authorized test environments and credentials.

## Manual Live Testing

Start SecBridge with the desired inputs
and outputs enabled:

```bash
python src/secbridge.py
```

Generate activity from another terminal:

| Activity | Command |
| --- | --- |
| DNS | `dig example.com` |
| HTTP | `curl http://example.com` |
| Network Connection | `curl https://example.com` |
| Syslog | `logger -t secbridge_test "SecBridge live test"` |
| Sudo | `sudo whoami` |

The corresponding input must be enabled
and configured to observe the activity.

Generate new events after starting SecBridge.

If local storage is enabled, monitor the
configured JSONL file:

```bash
tail -n 0 -F data/normalized.jsonl
```

Verify that events also appear in enabled
SIEM destinations.

See [Inputs](inputs.html) for event generation
instructions and [Scripts](scripts.html) for
remote Syslog testing.

## Continuous Integration

SecBridge uses GitHub Actions to automatically
run tests on pushes and pull requests targeting
the main and development branches.

The workflow is located at:

```text
.github/workflows/tests.yml
```

The workflow:

1. Checks out the repository.
2. Configures Python 3.14.
3. Installs dependencies and OCSF components.
4. Runs the automated Python test suite.
5. Enforces 100% statement coverage.

Live SIEM integration tests are performed
separately because they require configured
destinations and authentication credentials.

View results in
[GitHub Actions](https://github.com/alejandrog117/SecBridge/actions).


Coverage reports are generated in XML format and
uploaded to Codecov on pushes.

View coverage results in
[Codecov](https://app.codecov.io/gh/alejandrog117/SecBridge).

## Verified Testing Results

The following results were achieved during
SecBridge development.

| Test | Result |
| --- | --- |
| Automated Python Tests | 189 passed |
| Statement Coverage | 100% |
| OCSF Compliance | Passed |
| Splunk Integration | Passed |
| Wazuh Integration | Passed |
| Graylog Integration | Passed |
| Remote Syslog TCP | Passed |
| Remote Syslog Mutual TLS | Passed |
| GitHub Actions | Passed |

Each SIEM integration was verified independently.

These results represent a tested development
milestone and may change as new features
are introduced.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| pytest is unavailable | Activate the virtual environment |
| Missing OCSF toolkit | Run the OCSF setup script |
| Compliance test fails | Review schema version and event fields |
| Coverage requirement fails | Review uncovered source code |
| Integration test times out | Check destination services and connectivity |
| Authentication fails | Verify credentials and permissions |
| Certificate verification fails | Check certificate trust and hostname |
| Event is not found | Check index, time range, and configuration |
| GitHub Actions fails | Review workflow logs |

For destination-specific troubleshooting,
see [Outputs](outputs.html).

## Testing Limitations

- Integration tests use synthetic events and
  do not represent every production log format.
- Windows and macOS compatibility has not
  been verified.
- Simultaneous forwarding to all three SIEM
  platforms has not been verified together.
- Complete statement coverage does not guarantee
  functional correctness or security.
- Production-scale performance and load testing
  have not been completed.

See [Development](development.html) for
planned improvements.

## Related Documentation

- [Getting Started](getting-started.html)
- [Architecture](architecture.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Development](development.html)
