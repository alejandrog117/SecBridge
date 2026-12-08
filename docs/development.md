
---
title: Development
layout: default
---

# Development

SecBridge is designed to be modular and expandable.
New log sources, OCSF mappings, and output destinations
can be introduced without redesigning the entire application.

## Repository Structure

```text
SecBridge/
├── .github/             # GitHub Actions workflows
├── config/              # Configuration files
├── data/                # Local event storage
├── docs/                # Documentation website
├── scripts/             # Automation scripts
├── src/
│   ├── inputs/          # Log collection
│   ├── ocsf/            # Normalization and validation
│   ├── outputs/         # Output integrations
│   └── secbridge.py     # Main application
├── tests/               # Automated and integration tests
├── .gitignore
├── README.md
└── requirements-dev.txt
```

The `.venv/` and `ocsf/` directories are generated
during installation.

## Development Environment

Complete the installation instructions in
[Getting Started](getting-started.html).

Activate the virtual environment:

```bash
source .venv/bin/activate
```

| Component | Version or Technology |
| --- | --- |
| Operating System | Ubuntu |
| Python | 3.14 or newer |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Configuration | YAML |
| Testing | pytest and pytest-cov |
| Version Control | Git and GitHub |

## Extending SecBridge

### Adding an Input

Input modules are located in `src/inputs/`.

1. Identify the log format and supported event types.
2. Create an input module.
3. Integrate it with the input manager.
4. Add configuration settings.
5. Implement the required OCSF mappings.
6. Add tests and update documentation.

Input modules should handle malformed log entries
without unnecessarily interrupting the connector.

### Adding an OCSF Mapping

Mapping components are located in `src/ocsf/`.

1. Identify the appropriate OCSF event class.
2. Review required schema attributes.
3. Create a mapping function.
4. Register the mapping with the mapper registry.
5. Add automated and OCSF compliance tests.

All normalized events must pass OCSF validation
before being stored or forwarded.

For schema information, see the
[OCSF Schema Repository](https://github.com/ocsf/ocsf-schema).

### Adding an Output

Output modules are located in `src/outputs/`.

1. Identify the destination's ingestion methods.
2. Create an output module.
3. Implement authentication, formatting, and error handling.
4. Integrate it with the output manager.
5. Add configuration settings.
6. Add automated and integration tests.
7. Update documentation.

Output modules should accept validated OCSF events
and perform destination-specific formatting when required.

For additional implementation details, see
[Architecture](architecture.html).

## Git Branching

| Branch | Purpose |
| --- | --- |
| `main` | Stable project version |
| `development` | Active development and integration |
| Feature branches | Individual features and improvements |

Create a feature branch from development:

```bash
git checkout development
git pull --ff-only origin development
git checkout -b feature/feature-name
```

After implementing and testing changes, review
the modified files:

```bash
git status
git diff
```

Stage the intended changes, commit, and push:

```bash
git add -p
git commit -m "Describe the implemented changes"
git push -u origin feature/feature-name
```

New files must be staged separately using `git add`
with the appropriate file paths.

Submit a pull request targeting the development branch.
Stable changes can later be merged into main.

## Development Standards

- Maintain the modular project structure.
- Use descriptive function and variable names.
- Keep configuration separate from source code.
- Handle errors appropriately.
- Avoid hardcoding credentials.
- Validate normalized events against OCSF.
- Add tests for new functionality.
- Update documentation when functionality changes.
- Never commit sensitive logs, credentials, or private keys.

## Testing Requirements

Before submitting changes, run the complete automated
test suite with coverage verification:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

New integrations should also be tested against their
intended destinations when possible.

See [Testing](testing.html) for detailed instructions.

## Current Limitations

SecBridge is an academic project under active development.

- Limited input sources, event mappings, and output integrations.
- OCSF validation is performed individually for each event.
- No persistent event queues or automatic SIEM delivery retries.
- No automatic replay of previously collected logs.
- No automatic local storage retention management.
- Graylog forwarding uses unencrypted UDP.
- Native Windows and macOS support has not been verified.
- Large-scale performance testing has not been completed.
- Simultaneous delivery to all three supported SIEMs
  has not been verified together.

SecBridge is not currently considered production-ready.

## Future Development

The following improvements are planned or being considered.
They are not currently implemented unless otherwise documented.

### Input Expansion

- Generic JSON and Common Event Format (CEF).
- Native NetFlow and IPFIX ingestion.
- Additional Suricata and Zeek event types.
- Additional network protocol mappings, including DHCP, FTP, and NTP.
- Windows Event Logs.
- LDAP and Active Directory authentication logs.
- Cloud security and authentication logs.

### Output Expansion

- Elastic Stack and OpenSearch.
- Additional SIEM platforms.
- Encrypted Graylog forwarding.
- Additional forwarding protocols.

### Performance and Reliability

- Batch OCSF validation.
- Improved event processing efficiency.
- Configurable and persistent event queues.
- Automatic delivery retries.
- Log checkpoints and event replay.
- High-volume performance and load testing.

### Cross-Platform Support

- Native Windows and macOS support.
- Automatic operating system and architecture detection.
- Additional installation methods.
- Platform-independent configuration and log paths.

### Security Hardening

- Stronger configuration validation.
- Improved credential handling and transport security.
- Improved file and directory protection.
- Log entry size limits.
- Sensitive data filtering and redaction.
- Improved certificate management.
- Dependency integrity verification.
- Automated security scanning and testing.

### Monitoring and Management

- Connector health monitoring.
- Event processing statistics.
- Input and output status reporting.
- Improved error reporting.
- Configurable log rotation and retention.

## Contributing

Contributions are welcome in areas including
new integrations, OCSF mappings, bug fixes,
security, performance, testing, and documentation.

Before submitting changes, ensure existing tests pass
and new functionality is tested and documented.

## Reporting Issues

Report issues through
[GitHub Issues](https://github.com/alejandrog117/SecBridge/issues).

Include relevant information:

- Operating system and Python version.
- SecBridge version or commit.
- Affected input or output.
- Problem description and reproduction steps.
- Relevant error messages.

Remove credentials, private network information,
and sensitive log contents before submitting an issue.

## Project Information

SecBridge was developed as a CSC 499 Senior Design
project to explore standardized security log collection,
normalization, validation, and SIEM integration.

The project provides a foundation for expanding
security log interoperability through OCSF.

[SecBridge GitHub Repository](https://github.com/alejandrog117/SecBridge)
