
# SecBridge

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml)
[![codecov](https://codecov.io/gh/alejandrog117/SecBridge/branch/main/graph/badge.svg)](https://codecov.io/gh/alejandrog117/SecBridge)

SecBridge is a modular security log connector that collects
security events, normalizes them using the Open Cybersecurity
Schema Framework (OCSF), validates them, and forwards them
to supported SIEM platforms.

## Purpose

Security tools generate logs in different formats, making
integration across multiple SIEM platforms challenging.
SecBridge addresses this problem by converting security
events into a common format, reducing the need for
platform-specific connectors.

Its modular architecture allows developers to extend the
project with additional log sources and output destinations.

## Use Cases

- Centralize security logs from multiple sources.
- Normalize security events into a consistent OCSF format.
- Forward normalized events to one or more SIEM platforms.
- Store normalized events locally for review and analysis.
- Collect security logs from remote Linux systems.
- Develop and test custom security log integrations.
- Support cybersecurity labs and security monitoring environments.

## Features

- Suricata, Zeek, and Syslog input support.
- OCSF 1.7.0 normalization and validation.
- Local JSONL storage.
- Splunk, Wazuh, and Graylog integration.
- Remote Syslog collection over TCP and mutual TLS.
- Modular and configurable architecture.
- Automated testing and continuous integration.

## Documentation

For installation, configuration, supported integrations,
testing, troubleshooting, and development instructions,
visit the documentation website:

[SecBridge Documentation](https://alejandrog117.github.io/SecBridge/)

## Project Status

SecBridge is an academic project under active development.

Developed as a CSC 499 Senior Design project.

## License

SecBridge is licensed under the [MIT License](LICENSE).

For information about third-party software and its licenses,
see [Third-Party Licenses](THIRD_PARTY_LICENSES.md).
