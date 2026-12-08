
---
title: Outputs
layout: default
---

# Outputs

SecBridge forwards validated OCSF events to enabled
output destinations.

Multiple outputs can be enabled simultaneously
through the configuration file.

## Supported Outputs

| Output | Integration Method | Default Port |
| --- | --- | --- |
| Splunk | HTTP Event Collector (HEC) | 8088/TCP |
| Wazuh | JSONL file and log collector | Not applicable |
| Graylog | GELF UDP | 12201/UDP |
| Local Storage | JSONL file | Not applicable |

The receiving SIEM must be installed and configured
before enabling its corresponding output.

---

## Splunk

Splunk is a platform used to collect, search,
monitor, and analyze machine-generated data.

SecBridge forwards normalized OCSF events to Splunk
using the HTTP Event Collector (HEC).

### 1. Install Splunk

Install Splunk Enterprise using the official
installation instructions.

- [Splunk Downloads](https://www.splunk.com/en_us/download.html)
- [Splunk Documentation](https://docs.splunk.com/)

The default Splunk web interface is:

```text
http://localhost:8000
```

Replace localhost with the server address when
accessing Splunk remotely.

### 2. Create an Index

In the Splunk web interface:

1. Navigate to Settings.
2. Select Indexes.
3. Select New Index.
4. Enter secbridge as the index name.
5. Select Events as the index data type.
6. Save the index.

### 3. Enable HTTP Event Collector

In the Splunk web interface:

1. Navigate to Settings.
2. Select Data Inputs.
3. Select HTTP Event Collector.
4. Open Global Settings.
5. Enable All Tokens.
6. Enable SSL.
7. Verify that the HTTP port is 8088.
8. Save the settings.

### 4. Create an HEC Token

From the HTTP Event Collector page:

1. Select New Token.
2. Enter SecBridge as the token name.
3. Continue to the input settings.
4. Select _json as the source type.
5. Select secbridge as the default index.
6. Allow access to the secbridge index.
7. Review and create the token.
8. Copy the generated token.

Keep the token private.

Do not include it in the configuration file
or commit it to GitHub.

### 5. Configure SecBridge

Open the configuration file.

```bash
nano config/config.yaml
```

Under the outputs section, configure Splunk.

```yaml
splunk:
  enabled: true
  url: https://localhost:8088
  token_env: SPLUNK_HEC_TOKEN
  verify_ssl: true
```

If Splunk is installed on another machine,
replace localhost with its hostname or IP address.

The hostname must match the server certificate
when certificate verification is enabled.

SecBridge automatically appends the HEC event
endpoint when necessary.

### 6. Configure the Firewall

If Splunk is installed on a separate machine,
the receiving machine must allow HEC traffic.

On Ubuntu:

```bash
sudo ufw allow from TRUSTED_IP to any port 8088 proto tcp
```

On Windows, open PowerShell as an administrator:

```powershell
New-NetFirewallRule `
    -DisplayName "SecBridge Splunk HEC" `
    -Direction Inbound `
    -Protocol TCP `
    -LocalPort 8088 `
    -RemoteAddress TRUSTED_IP `
    -Action Allow
```

Replace TRUSTED_IP with the authorized SecBridge
machine's IP address.

Only create firewall rules when required.

### 7. Configure the HEC Token

On the SecBridge machine, activate the virtual
environment.

```bash
source .venv/bin/activate
```

Enter the HEC token without displaying it
in the terminal.

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

The environment variable must be available in
the terminal running SecBridge.

### 8. Start SecBridge

```bash
python src/secbridge.py
```

Generate new activity using an enabled input.

### 9. Verify Events in Splunk

Open Search & Reporting in the Splunk web interface.

Search for SecBridge events.

```spl
index=secbridge source=SecBridge
```

To display selected OCSF fields:

```spl
index=secbridge source=SecBridge
| table _time class_uid category_uid activity_id type_uid
```

To count events by OCSF class:

```spl
index=secbridge source=SecBridge
| stats count by class_uid
```

If fields are not automatically extracted,
use the spath command.

Select a time range that includes the generated
events.

### Splunk Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Invalid token | Verify the HEC token and environment variable |
| Connection refused | Check HEC status and listening port |
| Connection timeout | Check firewall and network connectivity |
| Certificate error | Verify certificate trust and hostname |
| No search results | Check the index, token permissions, and time range |
| Missing OCSF fields | Verify the source type and JSON field extraction |

Test TCP connectivity from the SecBridge machine.

```bash
nc -vz -w 5 SPLUNK_HOST 8088
```

Replace SPLUNK_HOST with the actual server address.

Keep certificate verification enabled whenever possible.
A trusted certificate should be configured for the
Splunk HEC endpoint.

---

## Wazuh

Wazuh is an open-source security monitoring
and threat detection platform.

SecBridge integrates with Wazuh by writing validated
OCSF events to a JSONL file monitored by a Wazuh
agent or manager log collector.

### Data Flow

```text
SecBridge
    |
wazuh_events.jsonl
    |
Wazuh Agent or Manager Log Collector
    |
Wazuh Manager
    |
Wazuh Indexer
    |
Wazuh Dashboard
```

### 1. Install Wazuh

Install Wazuh using the official installation
instructions.

- [Wazuh Website](https://wazuh.com/)
- [Wazuh Installation Guide](https://documentation.wazuh.com/current/installation-guide/index.html)

Two deployment options are available:

- Install SecBridge on the Wazuh manager machine.
- Install a Wazuh agent on the SecBridge machine
  and connect it to a remote Wazuh manager.

The Wazuh log collector must have access to the
JSONL file generated by SecBridge.

### 2. Configure SecBridge

Open the configuration file.

```bash
nano config/config.yaml
```

Under the outputs section, configure Wazuh.

```yaml
wazuh:
  enabled: true
  path: data/wazuh_events.jsonl
```

The Wazuh output operates independently of
SecBridge's optional local storage.

### 3. Determine the Absolute File Path

From the SecBridge project directory:

```bash
realpath data/wazuh_events.jsonl
```

Copy the resulting absolute path.

The Wazuh log collector requires access to
this file.

Start SecBridge and generate an event if the
file does not exist yet.

### 4. Configure the Wazuh Log Collector

On the machine containing the JSONL file,
open the Wazuh configuration.

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Add the following configuration inside an
existing ossec_config section.

```xml
<localfile>
  <log_format>json</log_format>
  <location>/absolute/path/to/SecBridge/data/wazuh_events.jsonl</location>
</localfile>
```

Replace the example location with the actual
absolute path.

Ensure the Wazuh log collector can access
the file and its parent directories.

Do not grant unrestricted permissions to
security log files.

### 5. Enable Wazuh Archives

By default, not every collected event generates
a Wazuh alert.

To make all collected events available for
searching, archive logging and indexing may
be required.

On the Wazuh manager, open:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Inside the existing global section, configure:

```xml
<logall_json>yes</logall_json>
```

This enables JSON archive logging.

Archive logging increases storage usage and may
retain sensitive information. Enable it only
when appropriate for the environment.

### 6. Enable Archive Indexing

For standard Wazuh installations using Filebeat,
open the Filebeat configuration.

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Locate the existing Wazuh module configuration
and enable archives.

```yaml
archives:
  enabled: true
```

Modify the existing archives setting rather than
creating a duplicate configuration.

Restart Filebeat after making the change.

```bash
sudo systemctl restart filebeat
```

### 7. Restart Wazuh

If the log collector is running on the manager:

```bash
sudo systemctl restart wazuh-manager
```

If the log collector is running on an agent:

```bash
sudo systemctl restart wazuh-agent
```

Restart the manager if its archive configuration
was modified.

### 8. Configure the Firewall

If a remote Wazuh agent is used, the Wazuh
manager must allow agent communication.

On the manager machine:

```bash
sudo ufw allow from TRUSTED_AGENT_IP to any port 1514 proto tcp
```

If automatic agent enrollment is required:

```bash
sudo ufw allow from TRUSTED_AGENT_IP to any port 1515 proto tcp
```

Replace TRUSTED_AGENT_IP with the authorized
agent machine's IP address.

These ports are used by Wazuh, not directly
by SecBridge.

A local Wazuh manager and SecBridge installation
does not require remote agent communication.

### 9. Start SecBridge

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate new activity using an enabled input.

Verify that the Wazuh output file contains events.

```bash
tail -f data/wazuh_events.jsonl
```

### 10. Verify Events in Wazuh

Open the Wazuh Dashboard.

Navigate to Discover or the corresponding
data exploration interface.

If necessary, create an index pattern or
data view using:

```text
wazuh-archives-*
```

Select timestamp as the time field when prompted.

Search for events containing OCSF fields,
such as class_uid or metadata.version.

The exact field names may depend on how
Wazuh processes and indexes the JSON data.

Collected events may appear in archives without
appearing in the security alerts index.

Custom Wazuh rules may be required to generate
alerts from specific OCSF events.

### Wazuh Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| JSONL file is empty | Check SecBridge output settings and validation |
| Wazuh cannot read the file | Verify file and directory permissions |
| Agent is disconnected | Check manager address, enrollment, and firewall |
| Events are missing from archives | Check log collector and archive configuration |
| Archives are not searchable | Check Filebeat and indexer status |
| Events do not generate alerts | Review Wazuh rules and decoders |

Useful diagnostic commands on the appropriate
Wazuh machine:

```bash
sudo systemctl status wazuh-manager
sudo systemctl status wazuh-agent
sudo systemctl status filebeat
```

Check the Wazuh service log.

```bash
sudo tail -f /var/ossec/logs/ossec.log
```

On the manager, check JSON archives.

```bash
sudo tail -f /var/ossec/logs/archives/archives.json
```

Only run commands for services installed
on the machine.

---

## Graylog

Graylog is a centralized log management and
analysis platform.

SecBridge forwards normalized OCSF events
using the Graylog Extended Log Format (GELF)
over UDP.

### 1. Install Graylog

Install Graylog using the official installation
instructions.

- [Graylog Website](https://graylog.org/)
- [Graylog Documentation](https://go2docs.graylog.org/)

The default Graylog web interface is commonly:

```text
http://localhost:9000
```

The actual address depends on the installation.

### 2. Create a GELF UDP Input

In the Graylog web interface:

1. Navigate to System.
2. Select Inputs.
3. Select GELF UDP from the input types.
4. Select Launch New Input.
5. Enter SecBridge GELF as the title.
6. Select the appropriate Graylog node or global input.
7. Configure the bind address.
8. Set the port to 12201.
9. Save and start the input.

Use an appropriate local listening address.

For a local-only installation, use 127.0.0.1.

For remote collection, use the appropriate
network interface address.

The address 0.0.0.0 listens on all IPv4 interfaces
and should only be used when appropriate.

### 3. Configure SecBridge

Open the configuration file.

```bash
nano config/config.yaml
```

Under the outputs section, configure Graylog.

```yaml
graylog:
  enabled: true
  host: localhost
  port: 12201
  protocol: udp
  compression: true
  chunking: true
```

Replace localhost with the Graylog server's
hostname or IP address when using a remote server.

Compression reduces the size of GELF messages.

Chunking allows larger messages to be divided
into smaller UDP packets.

### 4. Configure the Firewall

If Graylog is installed on a separate machine,
allow GELF UDP traffic on the receiving machine.

```bash
sudo ufw allow from TRUSTED_IP to any port 12201 proto udp
```

Replace TRUSTED_IP with the authorized SecBridge
machine's IP address.

The GELF input uses UDP, not TCP.

### 5. Start SecBridge

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate new activity using an enabled input.

### 6. Verify Events in Graylog

Open the Graylog web interface and navigate
to Search.

Search for SecBridge messages.

```text
source:SecBridge
```

Search for a specific OCSF class.

```text
class_uid:4001
```

Select a time range that includes the
generated events.

SecBridge includes the normalized OCSF event
in the GELF full_message field.

Selected OCSF identifiers are also included
as additional GELF fields for searching
and filtering.

The complete OCSF event may require additional
Graylog processing to extract all nested fields.

### Graylog Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| No messages received | Verify the GELF UDP input is running |
| Incorrect port | Match the configured port to the GELF input |
| Incorrect protocol | Verify that GELF UDP is selected |
| Remote messages missing | Check firewall and network configuration |
| Large messages missing | Check compression, chunking, and input limits |
| No search results | Verify the selected time range and streams |

On the Graylog machine, check listening
UDP ports.

```bash
sudo ss -ulnp
```

Verify that the GELF input is listening
on the configured address and port.

UDP does not provide delivery confirmation.
A successful UDP send does not guarantee that
Graylog received or indexed the event.

The current Graylog output does not provide
transport encryption.

---

## Local Storage

SecBridge can store validated OCSF events
locally without connecting to a SIEM.

Configure the storage section.

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Events are stored in JSONL format, with one
JSON object per line.

View stored events.

```bash
tail -n 5 data/normalized.jsonl
```

Monitor incoming events.

```bash
tail -f data/normalized.jsonl
```

Local storage can be used alongside any
supported SIEM output.

---

## Using Multiple Outputs

SecBridge supports enabling multiple destinations
in the same configuration.

For example:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: true
    url: https://SPLUNK_HOST:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl

  graylog:
    enabled: true
    host: GRAYLOG_HOST
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

Replace the example hostnames with the actual
destination addresses.

Each destination must be configured independently.

SecBridge attempts to forward each validated
event to all enabled outputs.

## Output Security

- Keep authentication tokens private.
- Keep HTTPS certificate verification enabled.
- Restrict firewall rules to authorized hosts.
- Avoid exposing SIEM management interfaces publicly.
- Protect normalized log files from unauthorized access.
- Use trusted networks for unencrypted UDP forwarding.
- Review storage and retention requirements.

## Current Limitations

- Automatic output delivery retries are not implemented.
- Persistent output queues are not implemented.
- Graylog forwarding supports UDP only.
- Graylog forwarding does not provide encryption.
- Wazuh requires an external log collector.
- Wazuh may require custom rules to generate alerts.
- Successful forwarding does not guarantee indexing.
- Simultaneous delivery to all three SIEMs has not
  been verified together.

## Additional Documentation

- [Configuration](configuration.html)
- [Getting Started and Troubleshooting](getting-started.html)
- [Testing](testing.html)
- [Development](development.html)
