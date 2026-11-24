
# SecBridge

**A Modular Security Log Connector Using OCSF**

SecBridge is a Python-based cybersecurity project developed for CSC 499 Senior Design. Its purpose is to collect security logs, normalize them using the Open Cybersecurity Schema Framework (OCSF), store them locally, and forward them to Security Information and Event Management (SIEM) platforms.

The goal is to simplify security log integration by reducing the need for separate connectors for each log source and SIEM.

## How It Works

**Security Log Sources → SecBridge → OCSF Normalization → Local Storage / SIEM**

1. **Collect:** Read security events from supported log sources.
2. **Normalize:** Convert events into a common OCSF-based format.
3. **Store:** Save normalized events locally as JSON Lines (JSONL).
4. **Forward:** Send normalized events to supported SIEM platforms.

## Current Features

- Suricata flow, alert, and DNS event processing
- OCSF-based event normalization
- Local JSONL storage
- Splunk Enterprise forwarding through HTTP Event Collector (HEC)
- YAML configuration files
- Configurable input and storage paths
- Optional Splunk forwarding
- Automated testing with pytest

## Project Structure

```text
SecBridge/
├── config/
│   ├── config.example.yaml
│   └── config.yaml          # Local configuration (Git ignored)
├── data/                    # Normalized events
├── src/
│   ├── config_loader.py
│   ├── secbridge.py
│   ├── inputs/
│   │   └── suricata.py
│   ├── ocsf/
│   │   ├── mapper.py
│   │   ├── alert_mapper.py
│   │   └── dns_mapper.py
│   └── outputs/
│       └── splunk.py
├── tests/
│   ├── test_secbridge.py
│   └── test_config.py
└── README.md
```

## Installation and Setup

### 1. Requirements

- Python 3 and pip
- Ubuntu Linux with Suricata installed
- PyYAML
- pytest (for testing)
- Splunk Enterprise with HEC enabled (optional)

### 2. Download SecBridge

```bash
git clone https://github.com/alejandrog117/SecBridge.git
cd SecBridge
```

### 3. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages:

```bash
python -m pip install PyYAML pytest
```

### 4. Configure SecBridge

Copy the example configuration:

```bash
cp config/config.example.yaml config/config.yaml
```

Edit your local configuration:

```bash
nano config/config.yaml
```

Example:

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false
    url: https://YOUR_SPLUNK_IP:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true
```

The complete configuration also contains placeholders for planned integrations such as Zeek, syslog, Wazuh, and Graylog.

Set `splunk.enabled` to `false` if you only want to normalize and store events locally.

Set it to `true` when Splunk forwarding is configured.

### 5. Configure Suricata

Verify that Suricata is running:

```bash
sudo systemctl status suricata
```

Check its events:

```bash
sudo tail -f /var/log/suricata/eve.json
```

Press `Ctrl + C` to stop viewing the logs.

The user running SecBridge must have permission to read the Suricata log.

### 6. Configure Splunk (Optional)

In Splunk Enterprise:

1. Navigate to Settings → Data Inputs → HTTP Event Collector.
2. Enable HEC.
3. Create a HEC token.
4. Select or create an index named `secbridge`.
5. Ensure the Splunk server is reachable from the computer running SecBridge.

Update `config/config.yaml` with your Splunk server address.

Enter your HEC token securely:

```bash
read -rsp "Enter Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Do not store the token in GitHub or in the configuration file.

For a local lab using a self-signed certificate, `verify_ssl: false` can be used temporarily. Use certificate verification for production deployments.

### 7. Run SecBridge

From the project directory:

```bash
python src/secbridge.py
```

SecBridge monitors new Suricata events, normalizes supported event types, and stores them locally.

If Splunk is enabled, it also attempts to forward events to the configured HEC endpoint.

Press `Ctrl + C` to stop the connector.

## Testing SecBridge

### 1. Run Automated Tests

```bash
python -m pytest tests/ -v
```

The current test suite contains seven tests covering:

- Configuration loading
- Suricata configuration
- Storage configuration
- Path resolution
- Suricata flow mapping
- Suricata alert mapping
- Suricata DNS mapping

### 2. Generate DNS Events

With SecBridge running, open another terminal:

```bash
nslookup example.com
```

Suricata should generate DNS events if it is monitoring the relevant traffic.

### 3. Verify Local Storage

Check the number of stored events:

```bash
wc -l data/normalized.jsonl
```

View recent events:

```bash
tail -n 5 data/normalized.jsonl
```

If you configured a different storage path, use that path instead.

### 4. Verify Splunk Forwarding

In Splunk Enterprise, search:

```spl
index=secbridge
```

For DNS events:

```spl
index=secbridge class_uid=4003
```

For network flow events:

```spl
index=secbridge class_uid=4001
```

Set the search time range appropriately.

## Future Development

Planned improvements include:

- Zeek and syslog input support
- Wazuh and Graylog output integrations
- Additional OCSF event mappings
- Expanded configuration validation
- More automated and integration tests
- Improved error handling and documentation

## Project Status

SecBridge is currently under active development.

The existing implementation supports Suricata event normalization, configurable JSONL storage, and optional Splunk forwarding.

Other input and output integrations are planned and are not yet implemented.
