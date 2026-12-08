
---
title: Testing
layout: default
---

# Testing

SecBridge includes automated tests to verify log
collection, OCSF normalization, validation,
configuration, storage, and event forwarding.

Integration tests are also provided to verify
communication with supported SIEM platforms.

## Testing Overview

| Test Type | Purpose |
| --- | --- |
| Unit Testing | Verifies individual components |
| OCSF Compliance Testing | Verifies normalized events against the OCSF schema |
| Code Coverage | Measures how much source code is exercised by tests |
| Integration Testing | Verifies event delivery and indexing in SIEM platforms |
| Continuous Integration | Automatically runs tests through GitHub Actions |

## Prerequisites

Complete the installation instructions in
[Getting Started](getting-started.html).

Activate the Python virtual environment.

```bash
source .venv/bin/activate
```

Run all testing commands from the SecBridge
project directory.

## Unit Testing

SecBridge uses pytest for automated testing.

Run the complete Python test suite.

```bash
python -m pytest
```

Run the tests with detailed output.

```bash
python -m pytest -v
```

The tests cover components including:

- Configuration loading.
- Input management.
- Log reading.
- Suricata event collection.
- Zeek event collection.
- Syslog event collection.
- OCSF event normalization.
- OCSF validation.
- Local storage.
- Splunk forwarding.
- Wazuh output.
- Graylog forwarding.
- Output management.
- Main application behavior.

Unit tests do not require live SIEM connections.

## OCSF Compliance Testing

SecBridge uses the official OCSF toolkit to verify
that normalized events conform to OCSF 1.7.0.

Compliance tests are performed during the initial
OCSF setup process and are included in the
automated Python test suite.

Run the complete test suite to verify compliance.

```bash
python -m pytest -v
```

The supported event mappings include:

| Input | Event Types |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

Events that fail runtime OCSF validation are not
stored or forwarded to enabled destinations.

## Code Coverage

SecBridge uses pytest-cov to measure source
code coverage.

Run the tests with coverage reporting.

```bash
python -m pytest -v --cov=src --cov-report=term-missing
```

The coverage report displays:

- Source files included in testing.
- Number of statements.
- Statements not exercised by tests.
- Coverage percentage.
- Missing line numbers.

To enforce the project's coverage requirement:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

The test command fails if the coverage requirement
is not met.

At the documented development milestone, SecBridge
passed 189 automated Python tests and achieved
100% statement coverage.

Complete statement coverage does not guarantee
that the application is free of defects or
security vulnerabilities.

---

## Integration Testing

Integration tests verify that SecBridge can process
a test event, normalize it, and deliver it to a
configured SIEM.

Unlike unit tests, integration tests require
access to a running and configured destination.

The integration scripts are located in:

```text
tests/integration/
```

### Available Integration Tests

| Script | Destination |
| --- | --- |
| `test_splunk.sh` | Splunk |
| `test_wazuh.sh` | Wazuh |
| `test_graylog.sh` | Graylog |

Each integration test uses a unique synthetic
Syslog event to verify the event processing
and delivery pipeline.

The scripts use temporary test resources and
attempt to clean them up after testing.

Successfully indexed test events may remain
in the receiving SIEM.

## Splunk Integration Test

Before running the test, verify that:

- Splunk Enterprise is running.
- HTTP Event Collector is enabled.
- A valid HEC token is available.
- The destination index exists.
- The Splunk management API is accessible.
- Required firewall rules are configured.

Run the integration test.

```bash
bash tests/integration/test_splunk.sh
```

The script prompts for connection information,
including:

- HEC URL.
- Splunk management API URL.
- Splunk username.
- Destination index.
- HEC token.
- Splunk password.
- SSL verification settings.

### Common Splunk Ports

| Service | Port | Protocol |
| --- | --- | --- |
| HTTP Event Collector | 8088 | TCP |
| Management API | 8089 | TCP |

The test verifies that SecBridge processes the
synthetic event and that the normalized event
can be found in Splunk.

For Splunk setup instructions, see
[Outputs](outputs.html).

## Wazuh Integration Test

Before running the test, verify that:

- Wazuh is running.
- The Wazuh log collector is configured.
- The configured JSONL file can be monitored.
- JSON archive logging is enabled.
- Archive indexing is enabled.
- The Wazuh indexer API is accessible.

Run the integration test.

```bash
bash tests/integration/test_wazuh.sh
```

The script prompts for connection information,
including:

- Wazuh indexer URL.
- Indexer username.
- Indexer password.
- Monitored JSONL file path.
- SSL verification settings.

### Common Wazuh Ports

| Service | Port | Protocol |
| --- | --- | --- |
| Wazuh Indexer API | 9200 | TCP |
| Agent Communication | 1514 | TCP |
| Agent Enrollment | 1515 | TCP |

Agent communication and enrollment ports are
only required when using a remote Wazuh agent
and the corresponding services.

The test verifies that the normalized event
can be found in the Wazuh archives index.

A successful integration test does not require
the event to generate a Wazuh security alert.

For Wazuh setup instructions, see
[Outputs](outputs.html).

## Graylog Integration Test

Before running the test, verify that:

- Graylog is running.
- A GELF UDP input is configured.
- The GELF input is listening on the correct port.
- The Graylog API is accessible.
- Required firewall rules are configured.

Run the integration test.

```bash
bash tests/integration/test_graylog.sh
```

The script prompts for connection information,
including:

- Graylog API URL.
- GELF destination hostname or IP address.
- GELF destination port.
- Graylog username.
- Graylog password.
- SSL verification settings when applicable.

### Common Graylog Ports

| Service | Port | Protocol |
| --- | --- | --- |
| GELF UDP Input | 12201 | UDP |
| Graylog Web Interface and API | 9000 | TCP |

The test verifies that SecBridge forwards the
normalized event and that the event can be
found in Graylog.

For Graylog setup instructions, see
[Outputs](outputs.html).

## Integration Test Process

The integration tests generally perform the
following steps:

1. Prepare temporary test resources.
2. Configure SecBridge for the selected destination.
3. Start SecBridge.
4. Generate a unique synthetic Syslog event.
5. Verify local OCSF normalization.
6. Forward the event to the selected destination.
7. Search the destination for the test event.
8. Verify expected OCSF fields.
9. Clean up temporary test resources.

The tests verify more than network connectivity
by checking whether the generated event is
searchable in the destination.

---

## Manual Live Testing

Manual testing can be performed using installed
and configured security log sources.

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate activity from another terminal.

### Generate DNS Activity

```bash
dig example.com
```

### Generate HTTP Activity

```bash
curl http://example.com
```

### Generate Network Connection Activity

```bash
curl https://example.com
```

### Generate Syslog Activity

```bash
logger -t secbridge_test "SecBridge live test"
```

### Generate Sudo Activity

```bash
sudo whoami
```

The corresponding input must be enabled and
configured to observe the generated activity.

If local storage is enabled, monitor the
normalized events.

```bash
tail -f data/normalized.jsonl
```

Verify that events also appear in any enabled
SIEM destinations.

For additional event generation instructions,
see [Inputs](inputs.html).

---

## Continuous Integration

SecBridge uses GitHub Actions to automatically
run its test suite.

The continuous integration workflow runs on
pushes and pull requests targeting the main
and development branches.

The workflow performs the following tasks:

1. Checks out the repository.
2. Configures Python 3.14.
3. Installs the required dependencies.
4. Sets up the OCSF schema and toolkit.
5. Runs the automated test suite.
6. Verifies the code coverage requirement.

The workflow requires 100% statement coverage.

The external SIEM integration tests are run
separately because they require configured
destinations and authentication credentials.

View workflow results in the Actions tab
of the GitHub repository.

[SecBridge GitHub Actions](https://github.com/alejandrog117/SecBridge/actions)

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

These results represent the tested development
milestone and may change as new functionality
is introduced.

---

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| pytest is not available | Activate the virtual environment and install dependencies |
| OCSF toolkit is missing | Run the OCSF setup script |
| Compliance test fails | Verify schema version and normalized event fields |
| Coverage requirement fails | Review uncovered source code |
| Integration test times out | Check destination services, network, and firewall |
| Authentication fails | Verify credentials and destination permissions |
| Certificate verification fails | Check certificate trust and hostname |
| Event is not found | Check destination index, time range, and configuration |
| GitHub Actions fails | Review the workflow logs |

For additional troubleshooting, including
firewall configuration, see
[Getting Started](getting-started.html).

## Testing Limitations

- Integration tests require configured SIEM platforms.
- Integration tests use synthetic events and do not
  represent every possible production log format.
- Windows and macOS compatibility has not been verified.
- Simultaneous forwarding to all three SIEM platforms
  has not been verified together.
- Code coverage does not guarantee complete security
  or functional correctness.
- Large-scale performance and load testing are
  planned for future development.

## Additional Documentation

- [Getting Started](getting-started.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Development](development.html)
