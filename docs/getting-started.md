
---
title: Getting Started
layout: default
---

# Getting Started

This guide explains how to install, configure, and run
SecBridge.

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

For additional information, see the [Scripts](scripts.html) page.

## 4. Activate the Virtual Environment

```bash
source .venv/bin/activate
```

Verify the Python version.

```bash
python --version
```

## 5. Create the Configuration File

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

Local storage can be used without connecting to a SIEM.

For more information, see the
[Configuration](configuration.html) page.

## 6. Connect Inputs and Outputs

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

## 7. Run SecBridge

Make sure the virtual environment is activated.

```bash
source .venv/bin/activate
```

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

## 8. Verify Local Storage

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

## 9. Stop SecBridge

Press Ctrl+C in the terminal running SecBridge.

To deactivate the Python virtual environment:

```bash
deactivate
```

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

If an event fails validation, it is not forwarded.

Check the following:

- The OCSF schema is installed.
- The OCSF toolkit is installed.
- The event type is supported.
- The source event contains the required fields.

Run the compliance tests.

```bash
python -m pytest tests/test_ocsf_compliance.py -v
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

Disabling verification should only be considered
temporarily in an isolated testing environment.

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
