# SecBridge

**A Modular Security Log Connector Using OCSF**

SecBridge is a Python-based cybersecurity project developed
for CSC 499 Senior Design. It collects security logs, converts
them into a common OCSF format, and sends them to supported
SIEM platforms.

The goal is to make it easier to connect different security
log sources and SIEMs without needing separate connectors
for each one.

## How It Works

Security Log Sources → SecBridge → OCSF → Local Storage / SIEM

- **Collect:** Read logs from supported sources.
- **Normalize:** Convert logs into OCSF format.
- **Store:** Optionally save normalized events locally.
- **Forward:** Send normalized events to configured SIEMs.

## Current Features

- Suricata flow, alert, and DNS support
- OCSF event normalization
- Local JSONL data storage
- Splunk forwarding through HEC
- YAML configuration
- Enable or disable local storage and SIEM forwarding
- Automatic data directory creation
- Graceful shutdown
- Automated testing with pytest
