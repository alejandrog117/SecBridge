---
title: Overview
layout: default
---

# SecBridge

**A modular security log connector using OCSF.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/alejandrog117/SecBridge/blob/main/LICENSE)
[![Tests](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml)
[![codecov](https://codecov.io/gh/alejandrog117/SecBridge/branch/main/graph/badge.svg)](https://codecov.io/gh/alejandrog117/SecBridge)

## Overview

SecBridge collects security logs from multiple sources,
normalizes and validates them using the Open Cybersecurity
Schema Framework (OCSF), and forwards them to supported
SIEM platforms.

By converting different log formats into a common schema,
SecBridge reduces the need for separate platform-specific
connectors. Its modular architecture allows developers
to add new inputs and outputs.

## Features

- OCSF 1.7.0 normalization and validation.
- Continuous collection from multiple log sources.
- Independently configurable inputs and outputs.
- Optional local JSONL storage.
- Remote Syslog collection over TCP and mutual TLS.
- Log rotation and truncation handling.
- Automated testing and continuous integration.

## Supported Inputs

| Input | Supported Events |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

See [Inputs](inputs.html) for setup instructions.

## Supported Outputs

| Destination | Integration Method |
| --- | --- |
| Splunk | HTTP Event Collector (HEC) |
| Wazuh | JSONL file and Wazuh log collector |
| Graylog | GELF over UDP |
| Local Storage | JSONL file |

Multiple destinations can be enabled simultaneously.

See [Outputs](outputs.html) for setup instructions.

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

Only events that pass OCSF validation are stored
or forwarded.

See [Architecture](architecture.html) for details.

## Getting Started

Visit [Getting Started](getting-started.html) to install,
configure, and run SecBridge.

## Documentation

| Page | Description |
| --- | --- |
| [Getting Started](getting-started.html) | Installation and execution |
| [Architecture](architecture.html) | Event processing and components |
| [Configuration](configuration.html) | Configuration fields and examples |
| [Inputs](inputs.html) | Log source setup |
| [Outputs](outputs.html) | SIEM integration setup |
| [Scripts](scripts.html) | Setup and automation scripts |
| [Testing](testing.html) | Automated and integration tests |
| [Development](development.html) | Extending SecBridge |

## Project Status

SecBridge was developed as a CSC 499 Senior Design project
and is currently tested on Ubuntu using Python 3.14
and OCSF 1.7.0.

The project remains under active development and is
not considered production-ready.

## Source Code

- [GitHub Repository](https://github.com/alejandrog117/SecBridge)
- [GitHub Issues](https://github.com/alejandrog117/SecBridge/issues)
- [MIT License](https://github.com/alejandrog117/SecBridge/blob/main/LICENSE)
