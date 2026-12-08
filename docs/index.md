
---
title: Overview
layout: default
---

# SecBridge

**A modular security log connector using OCSF.**

## Overview

SecBridge is a modular, Python-based security log connector
that collects security events from multiple sources, normalizes
and validates them using the Open Cybersecurity Schema
Framework (OCSF), and forwards them to supported Security
Information and Event Management (SIEM) platforms.

SecBridge was developed as a CSC 499 Senior Design project
to simplify security log integration by providing a common
format between different security tools and SIEM platforms.

## Purpose

Different security tools generate logs using different formats.
This can make collecting, processing, and analyzing security
events across multiple platforms difficult.

Integrating multiple security tools with multiple SIEM platforms
can also require separate connectors and normalization processes.

SecBridge addresses this problem by converting supported
security logs into a standardized OCSF format before storing
or forwarding them.

Its modular architecture allows new inputs and outputs to be
introduced without redesigning the entire application.

## Features

- Multiple security log inputs.
- OCSF 1.7.0 normalization and validation.
- Continuous log collection.
- Optional local JSONL storage.
- Multiple simultaneous output destinations.
- Independently configurable inputs and outputs.
- YAML-based configuration.
- Remote Syslog collection using TCP and mutual TLS.
- Log rotation and truncation handling.
- Automated unit and integration testing.
- Continuous integration through GitHub Actions.
- Modular architecture for future expansion.

## Supported Inputs

| Input | Supported Events |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

SecBridge currently supports nine event mappings
across three security log sources.

For installation and configuration instructions,
see [Inputs](inputs.html).

## Supported Outputs

| Output | Integration Method |
| --- | --- |
| Splunk | HTTP Event Collector (HEC) |
| Wazuh | JSONL file and Wazuh log collector |
| Graylog | GELF over UDP |
| Local Storage | JSONL file |

Multiple output destinations can be enabled
through the configuration file.

For connection instructions, see
[Outputs](outputs.html).

## How It Works

```text
Suricata       Zeek       Syslog
    |            |           |
    +------------+-----------+
                 |
           Input Manager
                 |
        OCSF Normalization
                 |
          OCSF Validation
                 |
         Validated Events
                 |
    +------------+------------+------------+
    |            |            |            |
Local Storage  Splunk       Wazuh       Graylog
```

1. Collect security logs from enabled inputs.
2. Normalize supported events into OCSF.
3. Validate events using the official OCSF toolkit.
4. Store validated events locally if enabled.
5. Forward validated events to enabled outputs.

Events that fail OCSF validation are not stored
or forwarded.

For additional information about the internal
components, see [Architecture](architecture.html).

## Quick Start

Clone the repository.

```bash
git clone https://github.com/alejandrog117/SecBridge.git
cd SecBridge
```

Run the automated setup script.

```bash
bash scripts/setup_ocsf.sh
```

Activate the Python virtual environment.

```bash
source .venv/bin/activate
```

Verify the installation.

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

Create the configuration file.

```bash
cp -n config/config.example.yaml config/config.yaml
```

Configure the required inputs and outputs.

```bash
nano config/config.yaml
```

Start SecBridge.

```bash
python src/secbridge.py
```

The quick-start commands assume the required system
packages and security log sources are installed.

For complete installation instructions, prerequisites,
virtual environment setup, and troubleshooting,
see [Getting Started](getting-started.html).

## Testing and Validation

SecBridge includes automated tests to verify its
components and supported integrations.

The following results were achieved during
the documented development milestone:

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

The SIEM integrations were verified individually.

These results do not guarantee that SecBridge
is free of defects or security vulnerabilities.

For testing instructions, see [Testing](testing.html).

## Documentation

| Page | Description |
| --- | --- |
| [Getting Started](getting-started.html) | Installation, setup, execution, and troubleshooting |
| [Architecture](architecture.html) | Internal components and event processing |
| [Configuration](configuration.html) | Configuration options and examples |
| [Inputs](inputs.html) | Supported log sources and connection instructions |
| [Outputs](outputs.html) | Supported SIEM integrations and configuration |
| [Scripts](scripts.html) | Automation scripts and remote Syslog setup |
| [Testing](testing.html) | Automated tests, coverage, and integration testing |
| [Development](development.html) | Repository structure, limitations, and future development |

## Project Status

SecBridge is an academic project under active development.

The current implementation has been developed and tested
on Ubuntu using Python 3.14 and OCSF 1.7.0.

Additional inputs, outputs, security improvements,
cross-platform support, and performance optimizations
are planned or being considered for future development.

SecBridge is not currently considered production-ready.

For additional information, see
[Development](development.html).

## Source Code

The SecBridge source code is available on GitHub.

- [GitHub Repository](https://github.com/alejandrog117/SecBridge)
- [GitHub Issues](https://github.com/alejandrog117/SecBridge/issues)
- [GitHub Actions](https://github.com/alejandrog117/SecBridge/actions)
