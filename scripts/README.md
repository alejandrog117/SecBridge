
# SecBridge Scripts

This directory contains utility scripts for setting up,
configuring, and validating SecBridge.

## Available Scripts

| Script | Description | Requirement |
|--------|-------------|-------------|
| `setup_ocsf.sh` | Installs dependencies and prepares the official OCSF schema and validation toolkit. | Required |
| `setup_rsyslog_receiver.sh` | Configures remote Syslog reception over TCP or mutual TLS. | Optional |
| `setup_rsyslog_sender.sh` | Configures remote machines to forward Syslog events. | Optional |
| `enroll_rsyslog_client.sh` | Signs and validates certificates for new encrypted Syslog clients. | Required for new mTLS clients |
| `validate_live_events.py` | Validates normalized events using real Suricata logs. | Optional |

## Notes

- Run `setup_ocsf.sh` after downloading SecBridge.
- Rsyslog setup scripts are only needed for configuring remote Syslog forwarding.
- Setup scripts do not need to run every time SecBridge starts.
- Detailed setup and usage instructions will be available on the documentation website.
