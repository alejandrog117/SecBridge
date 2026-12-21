# SecBridge Integration Tests

Integration tests verify event processing, OCSF
normalization, routing, local storage, and SIEM
forwarding.

Run all commands from the SecBridge project root.

## Prerequisites

Complete the SecBridge environment setup.

```bash
bash scripts/setup_ocsf.sh
source .venv/bin/activate
```

## Available Tests

| Script | Purpose | Live SIEM Required |
| --- | --- | --- |
| `test_routing.sh` | Routing rules and storage behavior | No |
| `test_multisource_routing.sh` | Multi-source routing | No |
| `test_splunk.sh` | Splunk ingestion and indexing | Yes |
| `test_wazuh.sh` | Wazuh collection and indexing | Yes |
| `test_graylog.sh` | Graylog ingestion and indexing | Yes |
| `test_live_splunk_routing.sh` | Selective Splunk forwarding | Yes |

## Simulated Routing Tests

```bash
bash tests/integration/test_routing.sh
bash tests/integration/test_multisource_routing.sh
```

These scripts use synthetic events, temporary
configurations, and simulated SIEM destinations.

The routing tests cover 18 scenarios across
Suricata, Zeek, and Syslog.

## Live SIEM Tests

### Splunk

Requires a configured HEC token and management
API access.

```bash
bash tests/integration/test_splunk.sh
```

### Wazuh

Requires a monitored JSONL file, archive indexing,
and Wazuh Indexer access.

```bash
bash tests/integration/test_wazuh.sh
```

### Graylog

Requires an active GELF UDP input and API access.

```bash
bash tests/integration/test_graylog.sh
```

### Live Splunk Routing

Requires an active Splunk HTTP Event Collector
and a valid HEC token.

```bash
bash tests/integration/test_live_splunk_routing.sh
```

The script verifies five routing scenarios and
generates a Splunk search query for indexing
confirmation.

## Test Environment

`common.sh` provides shared dependency checks,
temporary directory management, event generation,
and cleanup functions.

Integration scripts use isolated configurations
without modifying `config/config.yaml`.

Temporary test files are removed after execution.
Events forwarded to live SIEMs may remain indexed.

## Additional Documentation

- [Testing](../../docs/testing.md)
- [Routing](../../docs/routing.md)
- [Outputs](../../docs/outputs.md)
