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
Schema Framework (OCSF), and routes events to supported
SIEM platforms or local storage.

Users can configure routing rules to control which
events are forwarded, where they are sent, and
whether they are stored locally.

## Features

- OCSF 1.7.0 normalization and validation.
- Continuous multi-source log collection.
- Rules-based routing to multiple destinations.
- Source, event type, and regular expression filtering.
- Conditional local JSONL storage.
- Remote Syslog collection over TCP and mutual TLS.
- Log rotation and truncation handling.
- Automated testing and continuous integration.

## Supported Inputs

| Input | Supported Events |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

See [Inputs](inputs.html) for configuration instructions.

## Supported Outputs

| Destination | Integration Method |
| --- | --- |
| [Splunk](splunk.html) | HTTP Event Collector (HEC) |
| [Wazuh](wazuh.html) | JSONL file collection |
| [Graylog](graylog.html) | GELF over UDP |
| Local Storage | JSONL file |

Events can be routed to one or multiple destinations.

See [Routing](routing.html) for filtering rules
and destination selection.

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
| [Routing](routing.html) | Filtering, routing rules, and storage |
| [Outputs](outputs.html) | SIEM integration setup |
| [Scripts](scripts.html) | Setup and automation scripts |
| [Testing](testing.html) | Automated and integration tests |
| [Development](development.html) | Extending SecBridge |

## Project Status

SecBridge is under active development and is currently
tested on Ubuntu using Python 3.14 and OCSF 1.7.0.

SecBridge is not considered production-ready.

## Source Code

- [GitHub Repository](https://github.com/alejandrog117/SecBridge)
- [GitHub Issues](https://github.com/alejandrog117/SecBridge/issues)
- [MIT License](https://github.com/alejandrog117/SecBridge/blob/main/LICENSE)
