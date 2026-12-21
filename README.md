# SecBridge

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/alejandrog117/SecBridge/actions/workflows/tests.yml)
[![codecov](https://codecov.io/gh/alejandrog117/SecBridge/branch/main/graph/badge.svg)](https://codecov.io/gh/alejandrog117/SecBridge)

SecBridge is a modular security log connector that collects,
normalizes, validates, and routes security events using the
Open Cybersecurity Schema Framework (OCSF).

Users can configure rules to determine which events are
forwarded to one or more SIEM platforms and which events
are stored locally.

## Features

- Suricata, Zeek, and Syslog collection.
- OCSF 1.7.0 normalization and validation.
- Rules-based routing to multiple destinations.
- Source, event type, and regular expression filtering.
- Conditional local JSONL storage.
- Remote Syslog collection over TCP and mutual TLS.
- Automated testing and continuous integration.

## Supported Integrations

| Inputs | Outputs |
| --- | --- |
| Suricata | Splunk |
| Zeek | Wazuh |
| Syslog | Graylog |
| | Local JSONL Storage |

## Documentation

Visit the [SecBridge Documentation](https://alejandrog117.github.io/SecBridge/)
for installation, configuration, routing, integration,
testing, and development instructions.

## Project Status

SecBridge is under active development and is not
currently production-ready.

## License

SecBridge is licensed under the [MIT License](LICENSE).

See [Third-Party Licenses](THIRD_PARTY_LICENSES.md)
for additional licensing information.
