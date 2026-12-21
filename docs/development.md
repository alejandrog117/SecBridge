---
title: Development
layout: default
---

# Development

SecBridge uses a modular architecture that allows
developers to extend input sources, OCSF mappings,
routing filters, and output integrations.

## Repository Structure

```text
SecBridge/
├── .github/             # GitHub Actions workflows
├── config/              # Configuration files
├── data/                # Local event storage
├── docs/                # Documentation website
├── scripts/             # Setup and automation scripts
├── src/
│   ├── inputs/          # Log collection
│   ├── ocsf/            # Normalization and validation
│   ├── routing/         # Filtering and routing rules
│   ├── outputs/         # SIEM integrations
│   ├── config_loader.py # Configuration loading
│   └── secbridge.py     # Main application
├── tests/
│   ├── integration/     # Integration scripts
│   └── utilities/       # Testing utilities
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

The `.venv/` and `ocsf/` directories are generated
during installation.

See [Architecture](architecture.html) for component
responsibilities and event processing.

## Development Environment

Complete the [Getting Started](getting-started.html)
instructions and activate the virtual environment.

```bash
source .venv/bin/activate
```

| Component | Version or Technology |
| --- | --- |
| Tested Platform | Ubuntu AMD64 |
| Python | 3.14 or newer |
| OCSF Schema | 1.7.0 |
| OCSF Toolkit | 0.9.0 |
| Configuration | YAML |
| Testing | pytest and pytest-cov |
| Continuous Integration | GitHub Actions |
| Coverage Reporting | Codecov |

## Adding an Input

Input modules are located in `src/inputs/`.

1. Implement a reader for the supported log format.
2. Assign an `event_type` to each supported event.
3. Register the reader in `INPUT_READERS` within
   `src/inputs/manager.py`.
4. Add the required OCSF mappings.
5. Update `config/config.example.yaml`.
6. Add tests and input documentation.

Readers should handle malformed entries and support
shutdown through the provided stop event.

## Adding an OCSF Mapping

Mapping functions are located in
`src/ocsf/mappers/`.

1. Identify the appropriate OCSF event class.
2. Review required schema attributes.
3. Implement the mapping function.
4. Register the function in `MAPPERS` within
   `src/ocsf/mappers/registry.py`.
5. Add normalization and compliance tests.

Normalized events must pass OCSF validation
before storage or forwarding.

See the
[OCSF Schema Repository](https://github.com/ocsf/ocsf-schema)
for schema definitions.

## Extending Routing

Routing components are located in `src/routing/`.

| Module | Responsibility |
| --- | --- |
| `filters.py` | Evaluate event filters |
| `rules.py` | Validate routing rules |
| `manager.py` | Determine destinations and storage |

### Adding a Filter

1. Implement the matching function in `filters.py`.
2. Add the filter to `matches_filters()`.
3. Register and validate the filter in `rules.py`.
4. Add matching and validation tests.
5. Update the example configuration and routing guide.

### Adding Routing Rules

Existing filters and destinations can be combined
through `config/config.yaml` without modifying
Python source code.

See [Routing](routing.html) for supported filters
and rule behavior.

## Adding an Output

Output modules are located in `src/outputs/`.

1. Implement a destination-specific output handler.
2. Accept the normalized OCSF event and output settings.
3. Implement required formatting and authentication.
4. Register the handler in `OUTPUT_HANDLERS` within
   `src/outputs/manager.py`.
5. Update `config/config.example.yaml`.
6. Add automated and integration tests.
7. Document destination setup and verification.

The routing manager uses registered output names
to validate destination selections.

## Git Branching

| Branch | Purpose |
| --- | --- |
| `main` | Stable project version |
| `development` | Development and integration |
| `feature/*` | New functionality |
| `fix/*` | Bug fixes |
| `docs/*` | Documentation updates |

Create a feature branch from development.

```bash
git switch development
git pull --ff-only origin development
git switch -c feature/feature-name
```

Submit changes through a pull request targeting
`development`.

Verified changes can later be merged into `main`.

## Testing Requirements

Run the complete automated test suite before
submitting changes.

```bash
python -m pytest tests/ -q --cov=src --cov-report=term-missing --cov-fail-under=100
```

For routing changes, also run the simulated
integration tests.

```bash
bash tests/integration/test_routing.sh
bash tests/integration/test_multisource_routing.sh
```

New SIEM integrations should be verified against
their intended destinations.

See [Testing](testing.html) for additional instructions.

## Contribution Guidelines

- Maintain separation between collection, normalization,
  routing, and forwarding.
- Preserve compatibility with existing configurations.
- Include tests for new functionality and error handling.
- Update configuration examples and documentation.
- Keep credentials, private keys, and sensitive logs
  outside version control.

## Development Priorities

SecBridge remains under active development and
is not currently production-ready.

Areas being considered include:

- Additional log sources and SIEM integrations.
- Persistent event queues and delivery retries.
- Improved validation performance.
- Containerized and background service deployment.
- Configuration and credential security improvements.
- Event retention and sensitive data filtering.
- Expanded platform and performance testing.

See [Architecture](architecture.html) for current
implementation limitations.

## Reporting Issues

Report issues through
[GitHub Issues](https://github.com/alejandrog117/SecBridge/issues).

Include the operating system, Python version,
SecBridge commit, affected component, reproduction
steps, and relevant error messages.

Remove credentials and sensitive event data
before submitting reports.
