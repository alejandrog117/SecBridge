# Source Code

This folder contains the main code that powers SecBridge,
including log collection, normalization, validation, and
forwarding.

## Structure

| File or Folder | Description |
|---|---|
| `inputs/` | Collects logs from Suricata, Zeek, and Syslog. |
| `ocsf/` | Converts raw events into OCSF and validates them. |
| `outputs/` | Forwards normalized events to Splunk, Wazuh, and Graylog. |
| `config_loader.py` | Loads and manages configuration settings. |
| `secbridge.py` | Runs the connector and manages event processing and local storage. |

## How It Works

1. Collect raw security logs.
2. Normalize events into OCSF.
3. Validate normalized events.
4. Save events locally if enabled.
5. Forward events to enabled SIEMs.

## Documentation

More information about the architecture, event mappings,
and individual components will be available on the
SecBridge documentation website.
