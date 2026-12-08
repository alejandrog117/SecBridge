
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
| OCSF Compliance | Verifies normalized events against the OCSF schema |
| Code Coverage | Measures how much source code is exercised |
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

The tests cover:

- Configuration loading.
- Input management and log reading.
- Suricata, Zeek, and Syslog collection.
- OCSF normalization and validation.
- Local storage.
- Splunk, Wazuh, and Graylog outputs.
- Output management.
- Main application behavior.

Automated Python tests do not require live
SIEM connections.

## OCSF Compliance

SecBridge uses the official OCSF toolkit
to validate events against OCSF 1.7.0.

Compliance tests are included in the automated
Python test suite and are also performed
by the OCSF setup script.

| Input | Tested Event Types |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

Events that fail runtime OCSF validation
are not stored or forwarded.

## Code Coverage

SecBridge uses pytest-cov to measure
statement coverage.

Run the complete test suite with coverage
reporting:

```bash
python -m pytest -v --cov=src --cov-report=term-missing
```

Run the tests while enforcing the project's
100% statement coverage requirement:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

The coverage report identifies tested source
files, coverage percentages, and missing lines.

The command fails if tests fail or the
coverage requirement is not met.

## Integration Testing

Integration tests verify that SecBridge
can normalize a synthetic Syslog event
and deliver it to a configured SIEM.

Unlike automated Python tests, these tests
require running destination platforms.

Complete the appropriate destination setup
in [Outputs](outputs.html) before testing.

### Splunk

Requirements:

- Running Splunk Enterprise instance.
- Enabled HTTP Event Collector.
- Valid HEC token and destination index.
- Accessible management API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_splunk.sh
```

The script prompts for the HEC URL, management
API URL, username, index, token, password,
and certificate verification settings.

The test verifies that the normalized event
is searchable in Splunk.

### Wazuh

Requirements:

- Running Wazuh instance.
- Configured JSONL log collector.
- Enabled JSON archive logging and indexing.
- Accessible Wazuh indexer API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_wazuh.sh
```

The script prompts for the indexer URL,
username, password, monitored JSONL path,
and certificate verification settings.

The test verifies that the normalized event
is searchable in the Wazuh archives index.

The event does not need to generate a
Wazuh security alert.

### Graylog

Requirements:

- Running Graylog instance.
- Configured GELF UDP input.
- Accessible Graylog API.
- Authorized credentials.

Run:

```bash
bash tests/integration/test_graylog.sh
```

The script prompts for the API URL,
GELF destination address and port,
username, password, and certificate
verification settings when applicable.

The test verifies that the normalized event
is searchable in Graylog.

### Integration Ports

| Platform | Service | Default Port |
| --- | --- | --- |
| Splunk | HEC | 8088/TCP |
| Splunk | Management API | 8089/TCP |
| Wazuh | Indexer API | 9200/TCP |
| Graylog | GELF Input | 12201/UDP |
| Graylog | Web Interface and API | 9000/TCP |

Use the configured ports if they differ
from the defaults.

### Integration Test Process

Each integration test generally:

1. Creates temporary test resources.
2. Configures and starts SecBridge.
3. Generates a unique synthetic Syslog event.
4. Verifies local OCSF normalization.
5. Searches the destination for the event.
6. Verifies expected OCSF fields.
7. Cleans up temporary test resources.

Successfully indexed test events may
remain in the destination.

## Manual Live Testing

Start SecBridge with the desired inputs
and outputs enabled:

```bash
python src/secbridge.py
```

Generate activity from another terminal.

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

If local storage is enabled, monitor
normalized events:

```bash
tail -n 0 -F data/normalized.jsonl
```

Verify that events also appear in enabled
SIEM destinations.

For additional event generation instructions,
see [Inputs](inputs.html).

For remote Syslog testing, see
[Scripts](scripts.html).

## Continuous Integration

SecBridge uses GitHub Actions to automatically
run tests on pushes and pull requests
targeting the main and development branches.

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
| Integration test times out | Check services, network, and firewall |
| Authentication fails | Verify credentials and permissions |
| Certificate verification fails | Check certificate trust and hostname |
| Event is not found | Check index, time range, and configuration |
| GitHub Actions fails | Review workflow logs |

For additional troubleshooting, see
[Getting Started](getting-started.html).

## Testing Limitations

- Integration tests use synthetic events and
  do not represent every production log format.
- Windows and macOS compatibility has not
  been verified.
- Simultaneous forwarding to all three SIEM
  platforms has not been verified together.
- Complete statement coverage does not guarantee
  functional correctness or security.
- Large-scale performance and load testing
  have not been completed.

See [Development](development.html) for
planned improvements.
