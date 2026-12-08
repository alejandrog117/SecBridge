
---
title: Overview
layout: default
---

# SecBridge

## Overview

SecBridge is a modular, Python-based security log connector
that collects security events from multiple sources, normalizes
them using the Open Cybersecurity Schema Framework (OCSF),
and forwards them to supported Security Information and Event
Management (SIEM) platforms.

SecBridge was developed as a CSC 499 Senior Design project
to simplify security log integration by providing a common
format between different security tools and SIEM platforms.

## Purpose

Different security tools generate logs using different formats.
This can make collecting, processing, and analyzing security
events across multiple platforms difficult.

SecBridge addresses this problem by converting supported
security logs into a standardized OCSF format before storing
or forwarding them.

## Features

- Multiple security log inputs.
- OCSF 1.7.0 normalization and validation.
- Real-time log collection.
- Optional local JSONL storage.
- Multiple SIEM outputs.
- YAML-based configuration.
- Remote Syslog collection using TCP and mutual TLS.
- Automated unit and integration testing.
- Modular architecture for future expansion.

## Supported Inputs

| Input | Supported Events |
| --- | --- |
| Suricata | Flow, Alert, DNS |
| Zeek | Connection, DNS, HTTP |
| Syslog | Authentication, Sudo, System |

## Supported Outputs

| Output | Integration Method |
| --- | --- |
| Splunk | HTTP Event Collector (HEC) |
| Wazuh | JSONL file and Wazuh log collector |
| Graylog | GELF over UDP |
| Local Storage | JSONL file |

## How It Works

1. Collect security logs from enabled inputs.
2. Normalize supported events into OCSF.
3. Validate events using the official OCSF toolkit.
4. Store validated events locally if enabled.
5. Forward validated events to enabled outputs.

## Documentation

- [Getting Started](getting-started.html)
- [Architecture](architecture.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Scripts](scripts.html)
- [Testing](testing.html)
- [Development](development.html)

## Project Status

SecBridge is an academic project under active development.
Additional inputs, outputs, security improvements, and
performance optimizations are planned for future releases.

## Source Code

[SecBridge GitHub Repository](https://github.com/alejandrog117/SecBridge)
