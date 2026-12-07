# SecBridge Testing

This directory contains automated tests for SecBridge's input
modules, OCSF normalization, configuration, storage, and output
integrations.

## Requirements

- Linux
- Python 3
- Python virtual environment
- Development dependencies
- OCSF Schema 1.7.0
- OCSF Toolkit

## Setup

From the SecBridge root directory, run:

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
| `test_output_manager.py` | Output management, multiple destinations, and failure isolation. |
| `test_splunk.py` | Splunk HEC requests, authentication, payloads, and error handling (planned). |
| `test_wazuh.py` | Wazuh JSONL output, event preservation, permissions, and error handling. |
| `test_graylog.py` | Tests GELF formatting, severity mapping, timestamp conversion, GZIP compression, UDP chunking, event preservation, forwarding, and error handling. |
## Run Individual Tests

Example:

```bash
python -m pytest tests/test_suricata.py -v
```

## Input Testing

### Suricata

- Network flow events.
- DNS activity.
- Security alerts.
- OCSF normalization.

### Zeek

- Connection events.
- DNS activity.
- HTTP activity.
- OCSF normalization.

### Syslog

- SSH authentication events.
- PAM authentication and session events.
- Sudo activity.
- General system events.
- Remote syslog event parsing.
- OCSF normalization.

## Output Testing

### Splunk

Automated tests cover:

- HEC endpoint construction.
- Authentication token handling.
- JSON payload formatting.
- SSL certificate verification settings.
- Successful and unsuccessful HEC responses.
- Connection error handling.

Live forwarding requires a running Splunk instance,
a configured HEC endpoint, and an authentication token.

### Wazuh

Automated tests cover:

- JSONL file creation.
- OCSF event preservation.
- Appending multiple events.
- Restricted file permissions.
- File-writing error handling.

Live forwarding requires a configured Wazuh agent,
a Wazuh manager, and network connectivity.

End-to-end delivery testing is currently pending.

## Testing Utilities

| Utility | Description |
|---------|-------------|
| `scripts/validate_live_events.py` | Validates real Suricata events against the official OCSF schema. |

Example:

```bash
python scripts/validate_live_events.py < /var/log/suricata/eve.json
```

## Notes

- Tests use the official OCSF Schema 1.7.0 and Toolkit.
- Passing OCSF validation tests confirms schema compliance
  for the tested events.
- Automated output tests do not require active SIEM servers.
- Live forwarding, mutual TLS, and end-to-end integration
  require separate testing.
- Credentials and generated log files should not be
  committed to the repository.
