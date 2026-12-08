
---
title: Development
layout: default
---

# Development

SecBridge is designed to be modular and expandable.
Developers can introduce new log sources, OCSF
mappings, and output destinations without redesigning
the entire application.

## Repository Structure

```text
SecBridge/
├── .github/
├── config/
├── data/
├── docs/
├── scripts/
├── src/
│   ├── inputs/
│   ├── ocsf/
│   ├── outputs/
│   └── secbridge.py
├── tests/
├── .gitignore
├── README.md
└── requirements-dev.txt
```

| Directory | Purpose |
| --- | --- |
| `.github/` | GitHub Actions workflows |
| `config/` | Configuration files |
| `data/` | Local normalized event storage |
| `docs/` | Documentation website |
| `scripts/` | Installation and configuration scripts |
| `src/` | SecBridge source code |
| `src/inputs/` | Log collection components |
| `src/ocsf/` | OCSF mapping and validation |
| `src/outputs/` | Output integrations |
| `tests/` | Automated and integration tests |

## Development Environment

Complete the installation instructions in
[Getting Started](getting-started.html).

Activate the Python virtual environment.

```bash
source .venv/bin/activate
```

The current development environment uses:

| Component | Version |
| --- | --- |
| Operating System | Ubuntu |
| Python | 3.14 |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Configuration | YAML |
| Testing Framework | pytest |
| Version Control | Git and GitHub |

## Adding a New Input

New input modules should be located in:

```text
src/inputs/
```

To introduce a new log source:

1. Identify the source log format.
2. Identify supported event types.
3. Create an input module.
4. Integrate the module with the input manager.
5. Add configuration settings.
6. Create the required OCSF mappings.
7. Add automated tests.
8. Update the documentation.

Input modules should handle malformed log entries
without unnecessarily interrupting the connector.

## Adding a New OCSF Mapping

OCSF mapping components are located in:

```text
src/ocsf/
```

To introduce a new event mapping:

1. Identify the appropriate OCSF event class.
2. Review the required OCSF attributes.
3. Create a mapping function.
4. Register the mapping with the mapper registry.
5. Validate the normalized event.
6. Add automated and compliance tests.

All normalized events must pass OCSF validation
before being stored or forwarded.

For schema information, see:

- [OCSF Website](https://ocsf.io/)
- [OCSF Schema](https://github.com/ocsf/ocsf-schema)

## Adding a New Output

Output modules are located in:

```text
src/outputs/
```

To introduce a new output destination:

1. Identify the destination's supported ingestion methods.
2. Create an output module.
3. Implement authentication when required.
4. Implement event forwarding and error handling.
5. Integrate the module with the output manager.
6. Add configuration settings.
7. Create automated and integration tests.
8. Update the documentation.

Output modules should accept validated OCSF events
and handle destination-specific formatting when needed.

## Git Branching

SecBridge uses separate branches for development
and stable releases.

| Branch | Purpose |
| --- | --- |
| `main` | Stable project version |
| `development` | Active development and integration |
| Feature branches | Individual features and improvements |

Create a feature branch from development.

```bash
git checkout development
git pull origin development
git checkout -b feature/feature-name
```

After implementing and testing the changes:

```bash
git add .
git commit -m "Describe the implemented changes"
git push -u origin feature/feature-name
```

Submit a pull request targeting the development
branch for review and integration.

Stable changes can later be merged into main.

## Development Standards

Developers should follow these practices:

- Maintain the modular project structure.
- Use descriptive function and variable names.
- Keep configuration separate from source code.
- Handle errors appropriately.
- Avoid hardcoding credentials.
- Validate normalized events against OCSF.
- Add tests for new functionality.
- Update documentation when functionality changes.
- Avoid committing generated logs or sensitive files.

## Testing Requirements

Run the automated test suite before submitting
changes.

```bash
python -m pytest -v
```

Verify the project's coverage requirement.

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

New integrations should also be tested against
their intended destinations when possible.

For additional information, see [Testing](testing.html).

## Current Limitations

SecBridge is an academic project under active
development.

Current limitations include:

- Limited input sources and event mappings.
- Limited SIEM output integrations.
- Individual OCSF validation for each event.
- No persistent event delivery queue.
- No automatic output delivery retries.
- No automatic replay of previously collected logs.
- No automatic local storage retention management.
- Graylog forwarding uses unencrypted UDP.
- Native Windows and macOS support has not been verified.
- Large-scale performance testing has not been completed.
- Simultaneous delivery to all three supported SIEMs
  has not been verified together.

SecBridge should not be considered production-ready
without additional testing and security improvements.

## Future Development

The following improvements are planned or being
considered for future development.

### Additional Inputs

- Generic JSON logs.
- Common Event Format (CEF).
- NetFlow and IPFIX.
- Additional Suricata event types.
- Additional Zeek log types.
- Windows Event Logs.
- LDAP and Active Directory authentication logs.
- Cloud security and authentication logs.

### Additional Outputs

- Elastic Stack.
- OpenSearch.
- Additional SIEM platforms.
- Encrypted Graylog forwarding.
- Additional supported forwarding protocols.

### Performance Improvements

- Batch OCSF validation.
- Improved event processing efficiency.
- Configurable queue sizes.
- Persistent event queues.
- Automatic delivery retries.
- Improved high-volume log handling.
- Performance and load testing.

### Cross-Platform Support

- Native Windows support.
- Native macOS support.
- Automatic operating system detection.
- Automatic architecture detection.
- Additional installation methods.
- Platform-independent configuration options.

### Security Improvements

- Stronger configuration validation.
- Improved credential handling.
- Stronger transport security enforcement.
- Improved file and directory protection.
- Log entry size limits.
- Sensitive data filtering and redaction.
- Improved certificate management.
- Dependency integrity verification.
- Automated security scanning.
- Additional security testing.

These improvements have not all been implemented
and represent potential future development work.

### Monitoring and Management

- Connector health monitoring.
- Event processing statistics.
- Input and output status reporting.
- Improved error reporting.
- Configurable log retention.
- Improved operational visibility.

## Contributing

Contributions may include:

- New input integrations.
- New output integrations.
- Additional OCSF mappings.
- Bug fixes.
- Security improvements.
- Performance improvements.
- Automated tests.
- Documentation improvements.

Before submitting changes, verify that the existing
tests pass and that new functionality is documented.

## Reporting Issues

Issues can be reported through the SecBridge
GitHub repository.

Include the following information when applicable:

- Operating system and version.
- Python version.
- SecBridge version or commit.
- Relevant input or output.
- Description of the problem.
- Steps to reproduce the problem.
- Relevant error messages.

Remove credentials, private network information,
and sensitive log contents before submitting
an issue.

[SecBridge GitHub Issues](https://github.com/alejandrog117/SecBridge/issues)

## Project Information

SecBridge was developed as a CSC 499 Senior Design
project to explore standardized security log
collection, normalization, validation, and
SIEM integration.

The project provides a foundation for expanding
security log interoperability through OCSF.

[SecBridge GitHub Repository](https://github.com/alejandrog117/SecBridge)
