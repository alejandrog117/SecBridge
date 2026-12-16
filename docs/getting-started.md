---
title: Getting Started
layout: default
---

# Getting Started

Install, configure, and run SecBridge on Linux.

## Requirements

| Requirement | Description |
| --- | --- |
| Operating System | Ubuntu or compatible Debian-based Linux |
| Architecture | AMD64 (x86-64) |
| Python | 3.14 or newer |
| Log Source | At least one supported input |
| SIEM | Optional when using local storage |

SecBridge has been tested on Ubuntu. Windows and macOS
are not currently supported.

## 1. Installation

Install the required system packages.

```bash
sudo apt update
sudo apt install -y git curl tar
```

Clone the repository.

```bash
git clone https://github.com/alejandrog117/SecBridge.git
cd SecBridge
```

Run the setup script.

```bash
bash scripts/setup_ocsf.sh
```

The script prepares the Python environment, installs dependencies,
downloads and compiles the OCSF schema, installs the validation
toolkit, and runs OCSF compliance tests.

Follow any installation prompts.

Activate the virtual environment.

```bash
source .venv/bin/activate
```

Run all remaining commands from the SecBridge project directory.

## 2. Verify Installation

Run the automated test suite.

```bash
python -m pytest -v
```

Live log sources and SIEM connections are not required
for the automated Python tests.

See [Testing](testing.html) for coverage and integration tests.

## 3. Configuration

Create the configuration file.

```bash
cp -n config/config.example.yaml config/config.yaml
nano config/config.yaml
```

The following example collects Suricata events and stores
normalized events locally without forwarding them to a SIEM.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: false

  syslog:
    enabled: false

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false

  wazuh:
    enabled: false

  graylog:
    enabled: false
```

This example requires Suricata to be installed and generating
logs at the configured path.

Enable only the inputs and outputs you intend to use.

- [Configuration](configuration.html) — Configuration fields and examples.
- [Inputs](inputs.html) — Log source setup.
- [Outputs](outputs.html) — SIEM connection setup.

## 4. Run SecBridge

Activate the virtual environment if it is not already active.

```bash
source .venv/bin/activate
```

Start SecBridge.

```bash
python src/secbridge.py
```

To specify a different configuration file:

```bash
python src/secbridge.py --config config/config.yaml
```

Generate new activity after starting SecBridge because
existing input log files are initially read from the end.

Press `Ctrl+C` to stop SecBridge.

## 5. Verify Event Processing

If local storage is enabled, open another terminal
in the project directory and monitor normalized events.

```bash
tail -f data/normalized.jsonl
```

If SIEM outputs are enabled, verify that events appear
in the configured destinations.

See [Outputs](outputs.html) for destination-specific
verification instructions.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| Missing Python dependencies | Rerun `bash scripts/setup_ocsf.sh`. |
| Import errors | Activate `.venv` and run commands from the project directory. |
| Configuration errors | Check `config/config.yaml` against the example configuration. |
| Permission denied | Ensure SecBridge can read enabled input files and write to configured output paths. |
| No events collected | Verify the input is enabled, the log path is correct, and new supported events are being generated. |
| OCSF validation errors | Verify the OCSF installation and run the automated tests. |
| Events missing from SIEM | Check the output configuration and destination-specific setup instructions. |

## Next Steps

- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
