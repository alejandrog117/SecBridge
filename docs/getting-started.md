
---
title: Getting Started
layout: default
---

# Getting Started

This guide explains how to install, configure, test,
and run SecBridge.

## System Requirements

| Requirement | Description |
| --- | --- |
| Operating System | Ubuntu or compatible Debian-based Linux |
| Architecture | AMD64 (x86-64) |
| Python | 3.14 or newer |
| Git | Required to download the repository |
| Internet Connection | Required to download dependencies |
| Log Source | At least one supported input |
| SIEM | Optional if using local storage |

SecBridge has been developed and tested on Ubuntu.
Windows and macOS are not currently supported or tested.

## 1. Install Required Packages

Update the system package list and install the required tools.

```bash
sudo apt update
sudo apt install -y git curl tar
```

## 2. Download SecBridge

Clone the GitHub repository.

```bash
git clone https://github.com/alejandrog117/SecBridge.git
cd SecBridge
```

All remaining SecBridge commands should be executed
from the project directory unless otherwise specified.

## 3. Set Up OCSF and Python Dependencies

Run the OCSF setup script.

```bash
bash scripts/setup_ocsf.sh
```

This script performs the following tasks:

- Checks for a compatible Python version.
- Offers to install Python using uv if needed.
- Creates a Python virtual environment.
- Installs required Python packages.
- Downloads and compiles the OCSF 1.7.0 schema.
- Downloads the OCSF validation toolkit.
- Runs OCSF compliance tests.

Follow any interactive prompts displayed during
the installation process.

For additional information, see the [Scripts](scripts.html) page.

## 4. Set Up and Activate the Virtual Environment

A Python virtual environment isolates SecBridge's
Python dependencies from system packages and
other Python applications.

### Automatic Setup (Recommended)

The setup script in Step 3 automatically creates
the virtual environment in the `.venv` directory
and installs the required Python dependencies.

Manual creation is not necessary if the setup
script completes successfully.

### Manual Setup (Optional)

If manual creation is necessary, first verify
that Python 3.14 is installed.

```bash
python3.14 --version
```

If Python 3.14 is installed with virtual environment
support, create the environment from the SecBridge
project directory.

```bash
python3.14 -m venv .venv
```

If Python was installed using uv, an alternative
method is:

```bash
uv venv --python 3.14 .venv
```

Only one of these methods is required.

Do not recreate an existing working virtual
environment.

If Python or its virtual environment support
is missing, use the automated setup script
in Step 3.

After manually creating the virtual environment,
run the setup script again to install dependencies
and prepare OCSF.

```bash
bash scripts/setup_ocsf.sh
```

### Activate the Virtual Environment

```bash
source .venv/bin/activate
```

After activation, the terminal should normally
display `(.venv)` before the command prompt.

### Verify the Virtual Environment

Check the Python version.

```bash
python --version
```

Verify the location of the Python executable.

```bash
which python
```

Python must be version 3.14 or newer, and the
executable should be located inside the project's
`.venv/bin/` directory.

The virtual environment must be activated again
when opening a new terminal to run SecBridge
or its Python tests.

### Deactivate the Virtual Environment

When finished using SecBridge, the virtual
environment can be deactivated.

```bash
deactivate
```

Keep the virtual environment activated while
completing the remaining installation steps.

## 5. Verify the Installation

SecBridge includes an automated test suite
to verify the functionality of its components.

Make sure the virtual environment is activated.

```bash
source .venv/bin/activate
```

Run the complete automated test suite.

```bash
python -m pytest -v
```

To run the complete test suite with code coverage
and enforce the project's coverage requirement:

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

This command is also used by the project's
GitHub Actions continuous integration workflow.

The automated tests cover:

- Configuration loading.
- Input management.
- Log collection and reading.
- Suricata event processing.
- Zeek event processing.
- Syslog event processing.
- OCSF normalization.
- OCSF compliance and validation.
- Local JSONL storage.
- Splunk output.
- Wazuh output.
- Graylog output.
- Output management.
- Main application behavior.

### Expected Results

At the documented development milestone,
SecBridge achieved the following results:

| Test | Expected Result |
| --- | --- |
| Automated Python Tests | 189 passed |
| Statement Coverage | 100% |
| OCSF Compliance | Passed |

The number of tests may change as new
functionality is introduced.

The automated test suite does not require
live Suricata, Zeek, or SIEM connections.

Live SIEM integration tests are performed
separately and require configured destinations.

If any automated tests fail, review the
reported errors before continuing.

For additional testing instructions, see
the [Testing](testing.html) page.

## 6. Create the Configuration File

Copy the example configuration.

```bash
cp -n config/config.example.yaml config/config.yaml
```

Open the configuration file.

```bash
nano config/config.yaml
```

Enable the desired inputs, configure their log paths,
and enable the desired outputs.

Disable any inputs or outputs that are not
installed or configured.

Local storage can be used without connecting to a SIEM.

For more information, see the
[Configuration](configuration.html) page.

## 7. Connect Inputs and Outputs

SecBridge requires at least one enabled input that
produces supported security logs.

### Supported Inputs

- Suricata
- Zeek
- Syslog

See the [Inputs](inputs.html) page for installation,
configuration, and connection instructions.

### Supported Outputs

- Splunk
- Wazuh
- Graylog
- Local JSONL storage

See the [Outputs](outputs.html) page for SIEM
configuration and connection instructions.

## 8. Run SecBridge

Make sure the virtual environment is activated.

```bash
source .venv/bin/activate
```

If the Splunk output is enabled, configure the
HEC token before starting SecBridge.

For the default token environment variable:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

The environment variable name must match the
name specified in the configuration file.

Start SecBridge.

```bash
python src/secbridge.py
```

To use a specific configuration file:

```bash
python src/secbridge.py --config config/config.yaml
```

SecBridge will monitor enabled log sources, normalize
supported events, validate them against OCSF, and send
valid events to enabled destinations.

Generate new activity after starting SecBridge because
existing log files are initially read from the end.

## 9. Verify Local Storage

If local storage is enabled, normalized events are
stored in the configured JSONL file.

The default location is:

```text
data/normalized.jsonl
```

View the latest events.

```bash
tail -n 5 data/normalized.jsonl
```

Monitor incoming events in real time.

```bash
tail -f data/normalized.jsonl
```

Press Ctrl+C to stop monitoring the file.

If SIEM outputs are enabled, verify that the
normalized events also appear in their respective
destinations.

See the [Outputs](outputs.html) page for
destination-specific verification instructions.

## 10. Stop SecBridge

Press Ctrl+C in the terminal running SecBridge.

To deactivate the Python virtual environment:

```bash
deactivate
```

To run SecBridge again later, return to the
project directory and activate the environment.

```bash
cd ~/SecBridge
source .venv/bin/activate
python src/secbridge.py
```

Adjust the project directory if SecBridge was
installed in a different location.

If Splunk is enabled, make sure the HEC token
environment variable is available in the
current terminal.

---

# Troubleshooting

## Python or Dependency Errors

Check the Python version.

```bash
python --version
```

Activate the virtual environment.

```bash
source .venv/bin/activate
```

If required dependencies or OCSF files are missing,
run the setup script again.

```bash
bash scripts/setup_ocsf.sh
```

## Virtual Environment Errors

If activation fails because `.venv/bin/activate`
is missing, verify that you are in the SecBridge
project directory.

Check the current directory.

```bash
pwd
```

Check whether the virtual environment exists.

```bash
ls -la .venv
```

If the virtual environment is missing, run
the automated setup script again.

```bash
bash scripts/setup_ocsf.sh
```

Activate and verify the environment.

```bash
source .venv/bin/activate
python --version
which python
```

If manual creation fails because the venv module
is unavailable, install the virtual environment
support matching your Python installation or
use the automated setup script with uv.

Avoid installing SecBridge dependencies directly
into the system Python environment.

## Automated Test Failures

If the automated test suite fails, verify that:

- The virtual environment is activated.
- The correct Python version is installed.
- Required Python dependencies are installed.
- The OCSF schema has been downloaded and compiled.
- The OCSF validation toolkit is installed.

Run the setup script again if necessary.

```bash
bash scripts/setup_ocsf.sh
```

Run the complete test suite.

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

Review any failed tests and reported errors.

For additional information, see the
[Testing](testing.html) page.

## Permission Denied

SecBridge requires permission to read enabled input
log files and write to configured output locations.

Check the current user's groups.

```bash
groups
```

Check file permissions.

```bash
ls -l /var/log/suricata/eve.json
ls -l /opt/zeek/logs/current/
ls -l /var/log/syslog
ls -l /var/log/auth.log
```

Only check paths associated with installed inputs.

Check whether a log file is readable.

```bash
test -r /var/log/suricata/eve.json && echo "Readable"
```

If necessary, add the user to the appropriate group
after verifying the file's group ownership.

Common examples include:

```bash
sudo usermod -aG suricata "$USER"
sudo usermod -aG zeek "$USER"
sudo usermod -aG adm "$USER"
```

Only use the groups required by the enabled inputs.
Group names may vary depending on the installation.

Log out and log back in after changing group membership.

Avoid running SecBridge as root or granting unrestricted
permissions to security log files.

## No Events Are Being Collected

Check the following:

- The input is enabled in the configuration.
- The configured log path is correct.
- The input service is running.
- The log file contains new events.
- The current user can read the log file.
- The event type is supported by SecBridge.

Check service status where applicable.

```bash
sudo systemctl status suricata
sudo systemctl status rsyslog
```

For Zeek installations managed using ZeekControl:

```bash
sudo /opt/zeek/bin/zeekctl status
```

Monitor a log file to verify new events are generated.

```bash
tail -f /var/log/suricata/eve.json
```

## OCSF Validation Errors

SecBridge validates normalized events before storing
or forwarding them.

If an event fails validation, it is not stored
or forwarded.

Check the following:

- The OCSF schema is installed.
- The OCSF toolkit is installed.
- The event type is supported.
- The source event contains the required fields.

Run the automated test suite, which includes
OCSF compliance tests.

```bash
python -m pytest -v
```

## Connection Refused

A connection may be refused when the destination
service is not running or listening on the expected
address and port.

On the destination machine, check listening ports.

```bash
sudo ss -tulnp
```

Check the status of the relevant service.

```bash
sudo systemctl status SERVICE_NAME
```

Replace SERVICE_NAME with the actual service name.

Verify that the configured destination address and
port match the receiving service.

## Connection Timeout

A connection timeout may indicate a firewall,
routing, or network connectivity problem.

Check the local network configuration.

```bash
ip addr
ip route
```

Test connectivity to the destination.

```bash
ping -c 4 DESTINATION_IP
```

Install Netcat if needed.

```bash
sudo apt install -y netcat-openbsd
```

Test a TCP connection.

```bash
nc -vz -w 5 DESTINATION_IP 8088
```

Replace DESTINATION_IP and the port with the actual
destination information.

A successful ping does not guarantee that a TCP
or UDP connection is permitted.

## Firewall Configuration

When SecBridge and a receiving service are installed
on different machines, firewall rules may be required.

Only allow ports required by the configured integration.

### Common Ports

| Service | Port | Protocol | Purpose |
| --- | --- | --- | --- |
| Splunk HEC | 8088 | TCP | Event forwarding |
| Splunk Management API | 8089 | TCP | Integration testing |
| Graylog GELF | 12201 | UDP | Event forwarding |
| Graylog API | 9000 | TCP | Web interface and testing |
| Wazuh Agent | 1514 | TCP | Agent communication |
| Wazuh Enrollment | 1515 | TCP | Agent registration |
| Wazuh Indexer | 9200 | TCP | Integration testing |
| Remote Syslog | 5514 | TCP | Standard Syslog forwarding |
| Remote Syslog mTLS | 6514 | TCP | Encrypted Syslog forwarding |

These are common or SecBridge-specific default ports.
Actual ports may vary depending on the configuration.

### Ubuntu Firewall (UFW)

Check the firewall status on the receiving machine.

```bash
sudo ufw status verbose
```

The following commands are examples of firewall rules.
Replace TRUSTED_IP with the authorized sending
machine's IP address.

For Splunk HEC:

```bash
sudo ufw allow from TRUSTED_IP to any port 8088 proto tcp
```

For Graylog GELF:

```bash
sudo ufw allow from TRUSTED_IP to any port 12201 proto udp
```

For Wazuh agent communication:

```bash
sudo ufw allow from TRUSTED_IP to any port 1514 proto tcp
```

For Wazuh agent enrollment:

```bash
sudo ufw allow from TRUSTED_IP to any port 1515 proto tcp
```

For standard remote Syslog:

```bash
sudo ufw allow from TRUSTED_IP to any port 5514 proto tcp
```

For encrypted remote Syslog:

```bash
sudo ufw allow from TRUSTED_IP to any port 6514 proto tcp
```

Verify the firewall rules.

```bash
sudo ufw status numbered
```

Only apply rules for services being used.

Do not expose management APIs or indexer services
to the public internet.

If UFW is inactive, adding rules alone will not
activate firewall filtering. Follow the system
administrator's firewall policy before enabling it.

### Windows Firewall

If a receiving service such as Splunk is installed
on Windows, an inbound firewall rule may be required.

Open PowerShell as an administrator on the receiving
Windows machine.

For example, allow Splunk HEC traffic from an
authorized SecBridge machine.

```powershell
New-NetFirewallRule `
    -DisplayName "SecBridge Splunk HEC" `
    -Direction Inbound `
    -Protocol TCP `
    -LocalPort 8088 `
    -RemoteAddress TRUSTED_IP `
    -Action Allow
```

Replace TRUSTED_IP with the SecBridge machine's IP
address before running the command.

Only create additional rules if required.

### External Network Restrictions

If the receiving service is running and local firewall
rules are correct, traffic may still be blocked by:

- Virtual machine network settings.
- Hypervisor firewall rules.
- Router or network firewall rules.
- VPN restrictions.
- Institutional network policies.

Contact the network administrator if the connection
is blocked outside the local machine.

Do not disable security controls or bypass network
restrictions without authorization.

## SSL Certificate Errors

Certificate errors may occur when using HTTPS or
mutual TLS.

Check the following:

- The certificate is trusted.
- The certificate has not expired.
- The hostname matches the certificate.
- The correct CA certificate is installed.
- The client certificate matches its private key.

Certificate verification should remain enabled.

Resolve certificate trust and hostname errors
before forwarding sensitive security logs.

## Events Not Appearing in the SIEM

Check the following:

- The output is enabled.
- The destination address and port are correct.
- Required credentials are configured.
- The receiving service is running.
- Firewall rules permit the connection.
- Events pass OCSF validation.
- The correct SIEM index and time range are selected.

For destination-specific troubleshooting, see the
[Outputs](outputs.html) page.

---

## Next Steps

- [Architecture](architecture.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Outputs](outputs.html)
- [Scripts](scripts.html)
- [Testing](testing.html)
