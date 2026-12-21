---
title: Testing
layout: default
---

# Testing

SecBridge includes automated Python tests, OCSF
compliance checks, routing integration tests,
and live SIEM integration tests.

## Prerequisites

Complete the [Getting Started](getting-started.html)
instructions and activate the virtual environment.

```bash
source .venv/bin/activate
```

Run all commands from the SecBridge project root.

## Automated Testing

Run the complete Python test suite.

```bash
python -m pytest tests/ -v
```

The automated tests cover the following components.

| Component | Test Coverage |
| --- | --- |
| Configuration | Loading, required sections, invalid settings |
| Input Readers | Log parsing and event classification |
| Input Manager | Concurrent collection and worker management |
| Log Reader | Rotation, truncation, and incomplete lines |
| OCSF Mappers | Event normalization |
| OCSF Validator | Schema validation and error handling |
| Routing Filters | Source, event type, and regex matching |
| Routing Rules | Rule validation and destination selection |
| Routing Manager | Overlapping rules and default behavior |
| Output Manager | Selective forwarding and failure isolation |
| SIEM Handlers | Splunk, Wazuh, and Graylog output behavior |
| Main Application | Startup, processing, storage, and shutdown |

Run an individual test module.

```bash
python -m pytest tests/test_output_manager.py -v
```

## OCSF Compliance

SecBridge validates normalized events against the
compiled OCSF 1.7.0 schema using the official toolkit.

```bash
python -m pytest tests/test_ocsf_compliance.py -v
```

Compliance tests cover supported Suricata, Zeek,
and Syslog event mappings.

## Routing Tests

Run all routing-specific Python tests.

```bash
python -m pytest tests/test_routing_*.py -v
```

| Test Module | Purpose |
| --- | --- |
| `test_routing_filters.py` | Individual and combined filters |
| `test_routing_rules.py` | Rule configuration and validation |
| `test_routing_manager.py` | Routing decisions and storage behavior |

Additional routing tests are included in the
configuration, output manager, and application
test modules.

## Code Coverage

Generate a statement coverage report.

```bash
python -m pytest tests/ -q --cov=src --cov-report=term-missing
```

Enforce the project's 100% statement coverage requirement.

```bash
python -m pytest tests/ -q --cov=src --cov-report=term-missing --cov-fail-under=100
```

Statement coverage identifies executed source lines.
Integration testing is used separately to verify
behavior across components and external services.

## Integration Testing

Integration scripts are located in `tests/integration/`.

### Simulated Routing Tests

These tests use synthetic events and isolated
SIEM output handlers.

Running SIEM installations and credentials are
not required.

| Script | Purpose | Scenarios |
| --- | --- | --- |
| `test_routing.sh` | Routing rules and storage decisions | 8 |
| `test_multisource_routing.sh` | All supported input sources and event types | 10 |

```bash
bash tests/integration/test_routing.sh
```

```bash
bash tests/integration/test_multisource_routing.sh
```

The scenarios cover destination selection,
conditional storage, overlapping rules, duplicate
prevention, and default routing behavior.

### Live SIEM Integration Tests

Live integration tests require configured SIEM
destinations and any necessary credentials.

| Script | Requirements |
| --- | --- |
| `test_splunk.sh` | HEC token and Splunk management API |
| `test_wazuh.sh` | Monitored JSONL file and archive indexing |
| `test_graylog.sh` | GELF UDP input and Graylog API |
| `test_live_splunk_routing.sh` | Splunk HEC and token |

Run the corresponding integration script.

```bash
bash tests/integration/test_splunk.sh
bash tests/integration/test_wazuh.sh
bash tests/integration/test_graylog.sh
bash tests/integration/test_live_splunk_routing.sh
```

The individual SIEM scripts verify event indexing.

The live Splunk routing script verifies HEC
acceptance and generates a search query for
manual indexing confirmation.

## Live Routing Verification

Routing behavior has also been verified using
actual SIEM destinations.

### Splunk

| Event | Splunk | Local Storage |
| --- | --- | --- |
| Suricata Alert | Yes | Yes |
| Suricata DNS | No | Yes |
| Suricata Flow | Yes | No |
| Failed Authentication | Yes | Yes |
| Successful Authentication | No | Yes |

All five routing scenarios passed. Three events
were accepted by HEC and confirmed through
Splunk Search.

### Wazuh and Graylog

A failed SSH authentication event was routed
to both Wazuh and Graylog using the same
SecBridge configuration.

The normalized event was located in the Wazuh
archive index and Graylog search results using
a shared event identifier.

Example routing rule:

```yaml
- name: Failed Authentication
  filters:
    source: syslog
    event_type: authentication
    regex: 'Failed password'
  outputs:
    - wazuh
    - graylog
  store: true
```

See [Routing](routing.html) for complete
configuration examples.

## Continuous Integration

GitHub Actions runs the automated Python test
suite and enforces statement coverage.

The workflow is located in:

```text
.github/workflows/tests.yml
```

Live SIEM tests are performed separately because
they require external services and credentials.

- [GitHub Actions](https://github.com/alejandrog117/SecBridge/actions)
- [Codecov](https://app.codecov.io/gh/alejandrog117/SecBridge)

## Verified Testing Results

The following results represent the rules-based
routing development milestone.

| Test | Result |
| --- | --- |
| Automated Python Tests | 316 passed |
| Statement Coverage | 100% |
| OCSF Compliance | Passed |
| Routing Integration | 8/8 |
| Multi-Source Routing | 10/10 |
| Live Splunk Routing | 5/5 |
| Splunk Integration | Passed |
| Wazuh Integration | Passed |
| Graylog Integration | Passed |
| Live Wazuh and Graylog Multi-Destination Routing | Passed |
| Remote Syslog TCP | Passed |
| Remote Syslog Mutual TLS | Passed |

## Testing Limitations

- Synthetic events do not represent every possible log format.
- Simulated outputs do not verify external SIEM ingestion.
- Live tests require configured external services.
- Test events may remain indexed after temporary file cleanup.
- Production-scale performance has not been established.

## Related Documentation

- [Configuration](configuration.html)
- [Routing](routing.html)
- [Outputs](outputs.html)
- [Scripts](scripts.html)
- [Development](development.html)
