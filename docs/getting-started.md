---
title: Getting Started
layout: default
---

# Getting Started

Install SecBridge and verify event collection,
OCSF normalization, and local storage using a
sample Syslog event.

No SIEM installation is required for this example.

## Requirements

| Requirement | Description |
| --- | --- |
| Operating System | Ubuntu or compatible Debian-based Linux |
| Architecture | AMD64 (x86-64) |
| Python | 3.14 or newer |
| Dependencies | Git, curl, and tar |
| Internet Access | Required during installation |

SecBridge has been tested on Ubuntu AMD64.

## 1. Install SecBridge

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

The script prepares the Python environment,
installs dependencies, downloads the OCSF schema
and validation toolkit, and runs compliance tests.

Activate the virtual environment.

```bash
source .venv/bin/activate
```

Run the remaining commands from the project root.

## 2. Verify Installation

```bash
python -m pytest tests/ -q
```

The automated Python tests do not require running
SIEM platforms or live log sources.

## 3. Create a Sample Configuration

Create a sample log file and configuration.

```bash
mkdir -p data
touch data/sample.log
nano config/quickstart.yaml
```

Add the following configuration.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - data/sample.log

storage:
  enabled: true
  path: data/quickstart.jsonl

outputs: {}

routing:
  enabled: false
```

This configuration collects new Syslog entries
and stores validated OCSF events locally.

## 4. Start SecBridge

```bash
python -u src/secbridge.py --config config/quickstart.yaml
```

Confirm that local storage and Syslog monitoring
are enabled.

Keep SecBridge running while generating events
in a separate terminal.

## 5. Generate an Event

Open a second terminal and navigate to the
SecBridge project directory.

```bash
cd ~/SecBridge
```

Append a sample Syslog event.

```bash
printf '%s %s secbridge_demo: SecBridge verification event\n' \
  "$(date --iso-8601=seconds)" "$(hostname)" >> data/sample.log
```

SecBridge reads newly appended entries.
Generate the event after starting the connector.

## 6. Verify Local Storage

Display the most recent normalized event.

```bash
tail -n 1 data/quickstart.jsonl | python3 -m json.tool
```

The event should contain the following values.

| Field | Expected Value |
| --- | --- |
| `class_uid` | `0` |
| `metadata.version` | `1.7.0` |
| `metadata.product.name` | `Syslog` |
| `message` | `SecBridge verification event` |

Press `Ctrl+C` in the first terminal to stop
SecBridge.

## 7. Configure Your Environment

Create the primary configuration file from
the provided template.

```bash
cp -n config/config.example.yaml config/config.yaml
nano config/config.yaml
```

Enable the required inputs, storage settings,
and SIEM destinations.

Rules-based routing is disabled by default.
Enable it to filter events by source, event type,
or regular expression.

Start SecBridge using the primary configuration.

```bash
python -u src/secbridge.py
```

## Troubleshooting

| Issue | Resolution |
| --- | --- |
| Missing dependencies | Run `bash scripts/setup_ocsf.sh` |
| Import errors | Activate the virtual environment |
| Configuration errors | Verify YAML structure and required sections |
| No events collected | Confirm the input path and append new events |
| Missing local events | Check storage and routing settings |
| Validation errors | Verify OCSF setup and compliance tests |

## Next Steps

- [Configuration](configuration.html) — Configure SecBridge.
- [Inputs](inputs.html) — Connect security log sources.
- [Routing](routing.html) — Configure filtering and forwarding rules.
- [Outputs](outputs.html) — Connect SIEM destinations.
- [Testing](testing.html) — Run automated and integration tests.
