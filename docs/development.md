---
title: Development
layout: default
---

# Development

SecBridge is a modular security log connector
designed to support additional log sources,
OCSF mappings, and output destinations.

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

See [Architecture](architecture.html) for the
internal source directory structure and data flow.

## Development Environment

Complete the installation instructions in
[Getting Started](getting-started.html).

Activate the virtual environment:

```bash
source .venv/bin/activate
```

| Component | Version or Technology |
| --- | --- |
| Tested Operating System | Ubuntu AMD64 |
| Python | 3.14 or newer |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Configuration | YAML |
| Testing | pytest and pytest-cov |
| Version Control | Git and GitHub |
| Continuous Integration | GitHub Actions |
| Coverage Reporting | Codecov |

## Extending SecBridge

### Adding an Input

Input modules are located in `src/inputs/`.

1. Identify the log format and supported event types.
2. Implement an input module.
3. Register the input with the input manager.
4. Add configuration settings.
5. Implement the required OCSF mappings.
6. Add tests and update documentation.

Input modules should handle malformed entries
without unnecessarily interrupting the connector.

### Adding an OCSF Mapping

Mapping modules are located in `src/ocsf/mappers/`.

1. Identify the appropriate OCSF event class.
2. Review the required schema attributes.
3. Implement a mapping function.
4. Register the function with the mapper registry.
5. Add automated and OCSF compliance tests.
6. Update the supported event documentation.

All normalized events must pass OCSF validation
before being stored or forwarded.

See the
[OCSF Schema Repository](https://github.com/ocsf/ocsf-schema)
for schema definitions.

### Adding an Output

Output modules are located in `src/outputs/`.

1. Identify the destination's ingestion method.
2. Implement an output handler.
3. Implement authentication, formatting, and error handling.
4. Register the handler with the output manager.
5. Add configuration settings.
6. Add automated and integration tests.
7. Update documentation.

Output handlers should accept validated OCSF events
and perform destination-specific formatting.

## Git Branching

| Branch | Purpose |
| --- | --- |
| `main` | Stable project version |
| `development` | Active development and integration |
| `feature/*` | New features |
| `fix/*` | Bug fixes and improvements |
| `docs/*` | Documentation changes |

Create a feature branch from development:

```bash
git checkout development
git pull --ff-only origin development
git checkout -b feature/feature-name
```

Review changes before committing:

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

Stage new files separately using `git add`
with their corresponding file paths.

Submit a pull request targeting `development`.

Stable changes can later be merged into `main`.

## Development Standards

- Maintain the modular project structure.
- Use descriptive function and variable names.
- Keep configuration separate from source code.
- Handle errors appropriately.
- Avoid hardcoding credentials.
- Validate normalized events against OCSF.
- Add tests for new functionality.
- Update documentation when functionality changes.
- Never commit credentials, private keys, or sensitive logs.

## Testing Requirements

Before submitting changes, run:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

New integrations should also be tested against
their intended destinations.

GitHub Actions automatically runs tests on pushes
and pull requests targeting `main` and `development`.

Coverage reports are uploaded to Codecov on pushes.

See [Testing](testing.html) for detailed instructions.

## Current Limitations

SecBridge is an academic project under active
development and is not currently production-ready.

Current limitations include:

- Limited input sources and event mappings.
- Individual OCSF validation for each event.
- In-memory event queues.
- Sequential output forwarding.
- No automatic SIEM delivery retries.
- No automatic replay of historical events.
- No destination-specific event filtering.
- No configurable output priorities.
- No automatic storage retention management.
- Unencrypted Graylog UDP forwarding.
- Unverified Windows and macOS compatibility.
- Limited performance and scalability testing.

See [Architecture](architecture.html) and
[Testing](testing.html) for additional limitations.

## Future Development

The following improvements are planned or being
considered. They are not currently implemented
unless otherwise documented.

### Input Expansion

- Generic JSON ingestion.
- Common Event Format (CEF).
- NetFlow and IPFIX.
- Additional Suricata and Zeek event types.
- Additional network protocol mappings.
- Windows Event Logs.
- LDAP and Active Directory logs.
- Cloud security and authentication logs.

### Output Expansion

- Elastic Stack and OpenSearch.
- Additional SIEM integrations.
- Encrypted Graylog forwarding.
- Additional forwarding protocols.
- Destination-specific event filtering.
- Configurable output routing and priorities.

### OCSF Improvements

- Batch event validation.
- Additional OCSF event mappings.
- Improved event field enrichment.
- Reduced validation overhead.
- Schema and toolkit upgrade support.

### Performance and Reliability

- Configurable event queue capacity.
- Persistent event and delivery queues.
- Automatic delivery retries.
- Independent output processing.
- Log checkpoints and event replay.
- Graceful shutdown and queue flushing.
- High-volume performance and load testing.

### Cross-Platform Support

- Native Windows and macOS support.
- Additional processor architecture support.
- Automatic operating system and architecture detection.
- Platform-independent installation methods.
- Platform-independent configuration and log paths.

### Deployment

- Containerized deployment.
- Background service installation.
- Automated deployment configuration.
- Improved dependency management.

### Security Hardening

| Area | Planned Improvements |
| --- | --- |
| Configuration | Stronger type, value, and path validation |
| Input Processing | Bounded log lines and safer JSON parsing |
| File Security | Regular file checks and symlink protection |
| Authentication | Improved credential handling |
| Transport Security | Stronger HTTPS and destination validation |
| Network Requests | Timeouts, redirect controls, and response size limits |
| Certificate Management | Stronger certificate verification, renewal, and revocation |
| Installation | Download integrity and dependency verification |
| Privileged Scripts | Safer file operations and configuration replacement |
| Error Handling | Improved exit codes and sensitive diagnostic protection |
| Repository Security | Secret scanning and dependency auditing |
| Continuous Integration | Pinned actions and automated security scanning |

Security hardening remains an ongoing development
priority.

### Monitoring and Management

- Connector health monitoring.
- Event processing statistics.
- Input and output status reporting.
- Improved diagnostic reporting.
- Configurable log rotation and retention.
- Sensitive data filtering and redaction.

## Contributing

Contributions are welcome in areas including
new integrations, OCSF mappings, bug fixes,
security, performance, testing, and documentation.

Before submitting changes, ensure existing tests
pass and new functionality is tested and documented.

## Reporting Issues

Report issues through
[GitHub Issues](https://github.com/alejandrog117/SecBridge/issues).

Include:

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
