
---
title: Outputs
layout: default
---

# Outputs

SecBridge forwards validated OCSF events to enabled SIEM
destinations and optionally stores them locally.

Multiple outputs can be enabled simultaneously.
Only events that pass OCSF validation are stored or forwarded.

## Supported Outputs

| Output | Integration Method | Default Port |
| --- | --- | --- |
| Splunk | HTTP Event Collector (HEC) | 8088/TCP |
| Wazuh | JSONL file and log collector | Not applicable |
| Graylog | GELF UDP | 12201/UDP |
| Local Storage | JSONL file | Not applicable |

Each receiving SIEM must be installed and configured
before enabling its corresponding output.

## Common Network Ports

| Platform | Service | Default Port |
| --- | --- | --- |
| Splunk | Web Interface | 8000/TCP |
| Splunk | HTTP Event Collector | 8088/TCP |
| Splunk | Management API | 8089/TCP |
| Wazuh | Dashboard | 443/TCP |
| Wazuh | Agent Communication | 1514/TCP |
| Wazuh | Agent Enrollment | 1515/TCP |
| Wazuh | Indexer API | 9200/TCP |
| Graylog | Web Interface and API | 9000/TCP |
| Graylog | GELF UDP Input | 12201/UDP |

These are common default ports and may vary by installation.

Management and indexer API ports may be required for
integration testing but are not required for normal
SecBridge forwarding.

Only allow network connections required by your deployment.

## Prerequisites

Complete the installation instructions in
[Getting Started](getting-started.html).

From the SecBridge project directory:

```bash
source .venv/bin/activate
cp -n config/config.example.yaml config/config.yaml
```

At least one supported input must be enabled.

See [Inputs](inputs.html) and
[Configuration](configuration.html) for setup instructions.

---

## Splunk

SecBridge forwards normalized OCSF events to Splunk
using the HTTP Event Collector (HEC).

### Data Flow

```text
SecBridge
    |
HEC JSON Payload
    |
HTTPS
    |
Splunk HEC
    |
Splunk Index
    |
Search & Reporting
```

### 1. Install Splunk

Install Splunk Enterprise using the official documentation.

- [Splunk Downloads](https://www.splunk.com/en_us/download.html)
- [Splunk Documentation](https://docs.splunk.com/)

The default web interface is commonly:

```text
http://localhost:8000
```

Replace localhost with the server address when accessing
Splunk remotely.

### 2. Create an Index

In the Splunk web interface:

1. Navigate to Settings > Indexes.
2. Select New Index.
3. Enter `secbridge` as the index name.
4. Select Events as the index data type.
5. Save the index.

A different index name may be used if preferred.
Adjust the HEC token and search examples accordingly.

### 3. Enable HTTP Event Collector

Navigate to Settings > Data Inputs > HTTP Event Collector.

Open Global Settings and configure:

| Setting | Value |
| --- | --- |
| All Tokens | Enabled |
| Enable SSL | Enabled |
| HTTP Port | 8088 |

Save the settings.

The HEC port is separate from the Splunk web interface.

### 4. Create an HEC Token

From the HTTP Event Collector page:

1. Select New Token.
2. Enter `SecBridge` as the token name.
3. Continue to the input settings.
4. Select `_json` as the source type.
5. Select `secbridge` as the default index.
6. Allow access to the `secbridge` index.
7. Review and create the token.
8. Copy the generated token.

Keep the token private. Do not include it in configuration
files, screenshots, documentation, or Git commits.

### 5. Configure SecBridge

Open the configuration file:

```bash
nano config/config.yaml
```

Configure the Splunk output:

```yaml
outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true
```

Preserve other configuration sections.

Replace localhost with the Splunk server hostname
or IP address when necessary.

SecBridge automatically appends the HEC event endpoint
when necessary:

```text
https://localhost:8088/services/collector/event
```

Use HTTPS with a trusted server certificate.
The configured hostname or IP address must match
the certificate when verification is enabled.

Disabling certificate verification should only be
considered in controlled testing environments.

### 6. Configure the Firewall

For remote Splunk installations, allow HEC traffic
on the receiving machine.

On Ubuntu:

```bash
sudo ufw allow from TRUSTED_IP to any port 8088 proto tcp
sudo ufw status verbose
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

Replace `TRUSTED_IP` with the authorized SecBridge
machine's IP address.

Only modify firewall rules when necessary and authorized.

### 7. Configure the HEC Token

On the SecBridge machine:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Verify that the token is configured without displaying it:

```bash
if [ -n "$SPLUNK_HEC_TOKEN" ]; then
    echo "Splunk HEC token is configured."
else
    echo "Splunk HEC token is missing."
fi
```

Run SecBridge from the same terminal.

If a different environment variable name is configured,
use that name instead.

Follow the instructions in
[Running SecBridge](#running-secbridge).

### HEC Payload Structure

SecBridge wraps normalized OCSF events inside
an HEC-compatible JSON payload.

| Field | Purpose |
| --- | --- |
| source | Identifies SecBridge as the event source |
| sourcetype | Identifies the format as `_json` |
| event | Contains the normalized OCSF event |

Authentication uses the HEC token in the HTTP
Authorization header.

HEC acceptance does not guarantee that an event
has been indexed and is searchable.

### 8. Verify Events in Splunk

Open Search & Reporting and select a time range
that includes the generated events.

Display all SecBridge events:

```spl
index=secbridge source=SecBridge
```

Display selected OCSF fields:

```spl
index=secbridge source=SecBridge
| spath
| table _time metadata.product.name class_uid category_uid activity_id type_uid severity_id
```

Filter by input source:

```spl
index=secbridge source=SecBridge
| spath
| search metadata.product.name="Suricata"
```

Replace `Suricata` with `Zeek` or `Syslog` as needed.

Filter by OCSF class:

```spl
index=secbridge source=SecBridge
| spath
| search class_uid=4003
```

Use the appropriate class UID from the
[OCSF Search Reference](#ocsf-search-reference).

Count events by source and class:

```spl
index=secbridge source=SecBridge
| spath
| stats count by metadata.product.name class_uid
```

Verify the OCSF version:

```spl
index=secbridge source=SecBridge
| spath
| stats count by metadata.version
```

Display event activity over time:

```spl
index=secbridge source=SecBridge
| timechart span=1m count
```

The expected OCSF version is 1.7.0.

Field extraction may vary depending on the
Splunk configuration.

### Splunk Integration Test

```bash
bash tests/integration/test_splunk.sh
```

The test requires a configured Splunk installation,
HEC access, and authorized management API access.

See [Testing](testing.html) for complete instructions.

### Splunk Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Invalid token | Verify the token and environment variable |
| Connection refused | Check HEC status and listening port |
| Connection timeout | Check firewall and network connectivity |
| Certificate error | Verify certificate trust and hostname |
| No search results | Check the index, token permissions, and time range |
| Missing OCSF fields | Verify JSON field extraction |
| Integration test fails | Check HEC and management API connectivity |

Test HEC connectivity from the SecBridge machine:

```bash
nc -vz -w 5 SPLUNK_HOST 8088
```

For integration testing:

```bash
nc -vz -w 5 SPLUNK_HOST 8089
```

On a Linux Splunk server, verify the listening port:

```bash
sudo ss -ltnp | grep ':8088'
```

Replace `SPLUNK_HOST` with the actual server address.

A successful TCP connection does not confirm
authentication or event delivery.

---

## Wazuh

SecBridge integrates with Wazuh by writing validated
OCSF events to a JSONL file monitored by a Wazuh
agent or manager log collector.

SecBridge does not communicate directly with the
Wazuh API or indexer during normal forwarding.

### Data Flow

```text
SecBridge
    |
Wazuh JSONL Output
    |
Wazuh Agent or Manager Log Collector
    |
Wazuh Manager
    |
Filebeat
    |
Wazuh Indexer
    |
Wazuh Dashboard
```

This represents a standard deployment using Filebeat.

### 1. Install Wazuh

Install Wazuh using the official documentation.

- [Wazuh Website](https://wazuh.com/)
- [Wazuh Installation Guide](https://documentation.wazuh.com/current/installation-guide/index.html)

The dashboard is commonly accessed using:

```text
https://localhost
```

Replace localhost with the dashboard server address
when accessing Wazuh remotely.

### Deployment Options

| Deployment | Description |
| --- | --- |
| Local Manager | SecBridge runs on the Wazuh manager machine |
| Remote Manager | SecBridge runs on a machine with a Wazuh agent connected to a remote manager |

For remote deployments, the Wazuh agent must be
installed, enrolled, and connected to the manager.

### 2. Configure SecBridge

Open `config/config.yaml` and configure Wazuh:

```yaml
outputs:
  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl
```

The Wazuh output operates independently of
optional local storage.

Use separate paths for Wazuh output and local
storage to avoid duplicate writes.

### 3. Determine the Absolute File Path

From the SecBridge project directory:

```bash
realpath data/wazuh_events.jsonl
```

Copy the resulting absolute path.

If the file does not exist, start SecBridge and
generate a supported event before continuing.

Verify the file:

```bash
ls -l data/wazuh_events.jsonl
```

### 4. Configure the Wazuh Log Collector

On the machine containing the JSONL file:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Add the following inside an existing `ossec_config`
section:

```xml
<localfile>
  <log_format>json</log_format>
  <location>/absolute/path/to/SecBridge/data/wazuh_events.jsonl</location>
</localfile>
```

Replace the example location with the actual
absolute path.

Ensure the log collector can access the file
and its parent directories.

Inspect file and directory permissions:

```bash
ls -l data/wazuh_events.jsonl
namei -l "$(realpath data/wazuh_events.jsonl)"
```

Do not grant unrestricted permissions to security logs.

### 5. Enable Wazuh Archives

Not every collected event generates a Wazuh alert.

To make all collected events searchable, enable
archive logging and indexing when appropriate.

On the Wazuh manager:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Inside the existing `global` section, configure:

```xml
<logall_json>yes</logall_json>
```

Modify the existing setting if it is already present.

Archive logging increases storage usage and may
retain sensitive information.

| Data Type | Description |
| --- | --- |
| Archives | Collected events retained through archive logging |
| Alerts | Events matching Wazuh detection rules |

Additional Wazuh rules may be required to generate
alerts from specific OCSF events.

### 6. Enable Archive Indexing

For standard Wazuh deployments using Filebeat:

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Locate the existing Wazuh module configuration
and enable archives:

```yaml
filebeat.modules:
  - module: wazuh
    alerts:
      enabled: true
    archives:
      enabled: true
```

Modify the existing configuration rather than
creating a duplicate module.

Validate the Filebeat configuration:

```bash
sudo filebeat test config
```

Resolve configuration errors before restarting services.

### 7. Restart Services

On the Wazuh manager:

```bash
sudo systemctl restart wazuh-manager
sudo systemctl restart filebeat
```

If using a remote Wazuh agent, restart the agent
on the SecBridge machine:

```bash
sudo systemctl restart wazuh-agent
```

Only run commands for installed services.

### 8. Configure the Firewall

For remote agent deployments, allow agent
communication on the Wazuh manager:

```bash
sudo ufw allow from TRUSTED_AGENT_IP to any port 1514 proto tcp
```

If automatic agent enrollment is required:

```bash
sudo ufw allow from TRUSTED_AGENT_IP to any port 1515 proto tcp
```

Verify the firewall rules:

```bash
sudo ufw status verbose
```

Replace `TRUSTED_AGENT_IP` with the authorized
agent machine's IP address.

These ports are used by Wazuh, not directly
by SecBridge.

Local manager deployments do not require remote
agent communication.

### 9. Verify Wazuh Collection

Start SecBridge using the instructions in
[Running SecBridge](#running-secbridge).

Generate a supported event and monitor the
Wazuh output file:

```bash
tail -n 0 -F data/wazuh_events.jsonl
```

On the Wazuh manager, monitor collected archives:

```bash
sudo tail -n 0 -F /var/ossec/logs/archives/archives.json
```

This requires JSON archive logging to be enabled.

If the output file contains events but Wazuh
archives do not, check the log collector
configuration and permissions.

### 10. Verify Events in Wazuh Dashboard

Open the Wazuh Dashboard and navigate to Discover
or the corresponding data exploration interface.

Create an index pattern or data view if necessary:

```text
wazuh-archives-*
```

Select `timestamp` as the time field when prompted.

Select a time range that includes the generated events.

Depending on the configuration, OCSF fields may
appear under the `data` object.

| Field | Description |
| --- | --- |
| data.class_uid | OCSF event class |
| data.category_uid | OCSF event category |
| data.activity_id | OCSF activity identifier |
| data.type_uid | OCSF event type |
| data.metadata.product.name | Original security log source |
| data.metadata.version | OCSF version |

Inspect an indexed event to confirm the field names
before using the following searches.

Filter by input source:

```text
data.metadata.product.name: "Suricata"
```

Replace `Suricata` with `Zeek` or `Syslog` as needed.

Filter by OCSF class:

```text
data.class_uid: 4003
```

Verify the OCSF version:

```text
data.metadata.version: "1.7.0"
```

Adjust field names and query syntax according
to the dashboard configuration.

Collected events may appear in archives without
generating Wazuh alerts.

### Wazuh Integration Test

```bash
bash tests/integration/test_wazuh.sh
```

The test requires a configured Wazuh log collector,
a monitored JSONL file, archive indexing, and
authorized indexer access.

See [Testing](testing.html) for complete instructions.

### Wazuh Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| JSONL file is empty | Check output settings and validation |
| Wazuh cannot read the file | Verify file and directory permissions |
| Agent is disconnected | Check enrollment, manager address, and firewall |
| Events are missing from archives | Check log collector and archive configuration |
| Archives are not searchable | Check Filebeat and indexer status |
| Events do not generate alerts | Review Wazuh rules and decoders |
| Search fields are missing | Inspect the indexed JSON structure |
| Integration test fails | Verify indexer access and monitored file path |

Check installed services as applicable:

```bash
sudo systemctl status wazuh-manager
sudo systemctl status wazuh-agent
sudo systemctl status filebeat
sudo systemctl status wazuh-indexer
sudo systemctl status wazuh-dashboard
```

Review Wazuh logs:

```bash
sudo tail -n 50 /var/ossec/logs/ossec.log
```

Verify Filebeat:

```bash
sudo filebeat test config
sudo filebeat test output
sudo journalctl -u filebeat -n 50 --no-pager
```

For remote deployments, verify network connectivity:

```bash
nc -vz -w 5 WAZUH_MANAGER_HOST 1514
nc -vz -w 5 WAZUH_MANAGER_HOST 1515
```

For integration testing:

```bash
nc -vz -w 5 WAZUH_INDEXER_HOST 9200
```

Replace the example hostnames with the actual
server addresses.

---

## Graylog

SecBridge forwards normalized OCSF events to Graylog
using the Graylog Extended Log Format (GELF) over UDP.

### Data Flow

```text
SecBridge
    |
GELF Message
    |
Optional Compression and Chunking
    |
UDP Transport
    |
Graylog GELF Input
    |
Graylog Search
```

### 1. Install Graylog

Install Graylog using the official documentation.

- [Graylog Website](https://graylog.org/)
- [Graylog Documentation](https://go2docs.graylog.org/)

The default web interface is commonly:

```text
http://localhost:9000
```

Replace localhost with the server address when
accessing Graylog remotely.

### 2. Create a GELF UDP Input

In the Graylog web interface:

1. Navigate to System > Inputs.
2. Select GELF UDP.
3. Select Launch New Input.
4. Enter `SecBridge GELF` as the title.
5. Select the appropriate node or global input.
6. Configure the bind address.
7. Set the port to 12201.
8. Save and start the input.

Interface names may vary by Graylog version.

Select an appropriate bind address:

| Bind Address | Description |
| --- | --- |
| 127.0.0.1 | Local IPv4 connections only |
| Specific interface IP | Selected network interface |
| 0.0.0.0 | All IPv4 network interfaces |

For local-only installations, use `127.0.0.1`.

For remote collection, use the appropriate network
interface and restrict access to authorized senders.

### 3. Configure SecBridge

Open `config/config.yaml` and configure Graylog:

```yaml
outputs:
  graylog:
    enabled: true
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

Replace localhost with the Graylog server hostname
or IP address when necessary.

The host setting must contain a hostname or IP
address rather than a complete URL.

If the input is bound to `127.0.0.1`, use that
address when necessary.

### Compression and Chunking

| Setting | Purpose |
| --- | --- |
| compression | Reduces message size using gzip |
| chunking | Divides large messages into smaller UDP packets |

Graylog reassembles received message chunks.

Disabling chunking may prevent oversized messages
from being forwarded successfully.

Compression does not provide encryption.
UDP packets and message chunks may be lost.

### 4. Configure the Firewall

For remote Graylog installations, allow GELF UDP
traffic on the receiving machine:

```bash
sudo ufw allow from TRUSTED_IP to any port 12201 proto udp
sudo ufw status verbose
```

Replace `TRUSTED_IP` with the authorized SecBridge
machine's IP address.

The GELF input uses UDP, not TCP.

### GELF Message Structure

SecBridge wraps normalized OCSF events inside
GELF-compatible messages.

| Field | Purpose |
| --- | --- |
| version | GELF format version |
| host | Identifies SecBridge as the source |
| short_message | Short event description |
| full_message | Complete normalized OCSF event |
| timestamp | Event timestamp |
| _class_uid | OCSF event class |
| _category_uid | OCSF event category |
| _type_uid | OCSF event type |
| _severity_id | OCSF event severity |

Graylog may remove the leading underscore from
additional GELF fields when indexing them.

### 5. Verify Events in Graylog

Start SecBridge using the instructions in
[Running SecBridge](#running-secbridge).

Open Graylog Search and select a time range
that includes the generated events.

Display all SecBridge events:

```text
source:SecBridge
```

Filter by OCSF class:

```text
source:SecBridge AND class_uid:4003
```

Filter by severity:

```text
source:SecBridge AND severity_id:4
```

Filter by OCSF category:

```text
source:SecBridge AND category_uid:4
```

Use the appropriate identifiers from the
[OCSF Search Reference](#ocsf-search-reference).

### Inspect the Complete OCSF Event

1. Open a SecBridge message.
2. Expand the message details.
3. Locate the `full_message` field.
4. Inspect the normalized JSON event.
5. Verify the OCSF class and metadata fields.

The original security product is identified by
`metadata.product.name`.

The expected OCSF version is 1.7.0.

Nested fields inside `full_message` may require
Graylog extractors or processing pipelines before
they become individually searchable.

Indexed OCSF identifiers can also be used to
create dashboard widgets for event classes,
categories, severity, and activity over time.

### Graylog Integration Test

```bash
bash tests/integration/test_graylog.sh
```

The test requires an active GELF UDP input
and authorized Graylog API access.

See [Testing](testing.html) for complete instructions.

### Graylog Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| No messages received | Verify the GELF UDP input is running |
| Incorrect port | Match the configured port to the GELF input |
| Incorrect protocol | Verify GELF UDP is selected |
| Remote messages missing | Check firewall and network configuration |
| Large messages missing | Check compression, chunking, and input limits |
| No search results | Check the time range and streams |
| Missing OCSF fields | Inspect full_message or configure field extraction |
| Integration test fails | Check GELF input and API connectivity |

On the Graylog machine, verify the listening port:

```bash
sudo ss -ulnp | grep ':12201'
```

For systemd-based installations:

```bash
sudo systemctl status graylog-server
sudo journalctl -u graylog-server -n 50 --no-pager
```

Container-based installations require different
service management commands.

For integration testing:

```bash
nc -vz -w 5 GRAYLOG_HOST 9000
```

This checks TCP connectivity to the Graylog API,
not GELF UDP delivery.

UDP does not provide delivery confirmation.
The current Graylog output does not provide
transport encryption.

---

## OCSF Search Reference

Use the following identifiers when filtering
normalized events in supported SIEMs.

### Event Classes

| OCSF Class | Class UID |
| --- | --- |
| Network Activity | 4001 |
| Detection Finding | 2004 |
| DNS Activity | 4003 |
| HTTP Activity | 4002 |
| Authentication | 3002 |
| Base Event | 0 |

### Event Categories

| OCSF Category | Category UID |
| --- | --- |
| Network Activity | 4 |
| Findings | 2 |
| Identity and Access Management | 3 |
| Uncategorized | 0 |

### Example Searches

| Event | Splunk Filter | Wazuh Filter | Graylog Filter |
| --- | --- | --- | --- |
| Network | `class_uid=4001` | `data.class_uid:4001` | `class_uid:4001` |
| Detection | `class_uid=2004` | `data.class_uid:2004` | `class_uid:2004` |
| DNS | `class_uid=4003` | `data.class_uid:4003` | `class_uid:4003` |
| HTTP | `class_uid=4002` | `data.class_uid:4002` | `class_uid:4002` |
| Authentication | `class_uid=3002` | `data.class_uid:3002` | `class_uid:3002` |
| Base Event | `class_uid=0` | `data.class_uid:0` | `class_uid:0` |

Apply these filters to the search examples
provided in each SIEM section.

Field names and extraction behavior may vary
depending on the receiving platform configuration.

---

## Local Storage

SecBridge can store validated OCSF events locally
without connecting to a SIEM.

Local storage can also operate alongside any
supported SIEM output.

### Configuration

Open `config/config.yaml` and configure storage:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Relative paths are resolved from the SecBridge
project directory. Absolute paths can also be used.

Each line in the output file contains an individual
normalized JSON object.

### Verify Stored Events

View recent events:

```bash
tail -n 5 data/normalized.jsonl
```

Monitor incoming events:

```bash
tail -n 0 -F data/normalized.jsonl
```

For formatted JSON output, optionally install jq:

```bash
sudo apt install -y jq
```

Display recent formatted events:

```bash
tail -n 5 data/normalized.jsonl | jq .
```

Count events by source and class:

```bash
jq -r '[.metadata.product.name, .class_uid] | @tsv' data/normalized.jsonl | sort | uniq -c
```

See [Inputs](inputs.html) for additional filtering examples.

### File Permissions and Storage Usage

```bash
ls -l data/normalized.jsonl
du -h data/normalized.jsonl
df -h .
```

SecBridge uses restrictive permissions when creating
new event files. Existing files and directories
must also have appropriate permissions.

Automatic retention, compression, and rotation
of stored events are not currently implemented.

Users are responsible for managing stored events.

### Disable Local Storage

```yaml
storage:
  enabled: false
  path: data/normalized.jsonl
```

Disabling local storage does not prevent forwarding
to enabled SIEM outputs or delete existing files.

The Wazuh output file is controlled separately.

---

## Using Multiple Outputs

SecBridge supports multiple enabled destinations
in the same configuration.

### Data Flow

```text
Validated OCSF Event
         |
         +----> Optional Local Storage
         |
    Output Manager
         |
         +----> Splunk
         |
         +----> Wazuh
         |
         +----> Graylog
```

### Example Configuration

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

Merge these settings into a configuration containing
at least one enabled input.

Each destination must be configured independently.

### Output Error Handling

The output manager attempts to forward each validated
event to all enabled outputs sequentially.

If one destination encounters an error, SecBridge
attempts to continue forwarding to the remaining
destinations.

A slow or unavailable destination may delay processing.

Automatic delivery retries and persistent output
queues are not currently implemented.

---

## Running SecBridge

After configuring the required inputs and outputs,
activate the virtual environment:

```bash
source .venv/bin/activate
```

If Splunk is enabled, configure the HEC token:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Start SecBridge:

```bash
python src/secbridge.py
```

Alternatively, specify the configuration file:

```bash
python src/secbridge.py --config config/config.yaml
```

Generate new events using an enabled input.

For Syslog:

```bash
logger -t secbridge_test "SecBridge output test"
```

For Suricata or Zeek:

```bash
dig example.com
curl http://example.com
```

Event generation depends on the enabled inputs
and monitored network interfaces.

See [Inputs](inputs.html) for additional examples.

### Verify Delivery

| Destination | Verification Method |
| --- | --- |
| Splunk | HEC response and index search |
| Wazuh | JSONL file, archives, and indexer search |
| Graylog | Search for the received GELF message |
| Local Storage | Inspect the configured JSONL file |

Successful forwarding does not necessarily guarantee
successful indexing.

Verify events at each final destination.

### Stop SecBridge

Press Ctrl+C to stop the connector.

Remove the Splunk token from the current shell
when it is no longer required:

```bash
unset SPLUNK_HEC_TOKEN
```

Deactivate the virtual environment:

```bash
deactivate
```

---

## Integration Testing

SecBridge includes separate integration tests
for each supported SIEM.

| Destination | Command |
| --- | --- |
| Splunk | `bash tests/integration/test_splunk.sh` |
| Wazuh | `bash tests/integration/test_wazuh.sh` |
| Graylog | `bash tests/integration/test_graylog.sh` |

Each test requires its corresponding SIEM to
be installed and configured.

The tests generate synthetic Syslog events,
process them through SecBridge, and verify
their presence at the selected destination.

### Verified Integration Results

| Integration | Result |
| --- | --- |
| Splunk | Passed |
| Wazuh | Passed |
| Graylog | Passed |
| Wazuh and Graylog Simultaneously | Verified |
| All Three SIEMs Simultaneously | Not yet verified |

These results reflect the documented development
milestone and do not guarantee every deployment
combination will operate successfully.

For automated Python tests, coverage verification,
and detailed integration testing instructions,
see [Testing](testing.html).

---

## General Troubleshooting

If events are not appearing in configured destinations:

1. Verify that an enabled input is generating supported events.
2. Review SecBridge output for mapping and validation errors.
3. Inspect the local storage file if enabled.
4. Verify output settings, addresses, ports, and credentials.
5. Confirm that the receiving services are running.
6. Check firewall rules and network connectivity.
7. Verify the SIEM index, search fields, and time range.
8. Run the corresponding integration test.

Restart SecBridge after modifying its configuration.

### Network Diagnostic Commands

Install Netcat if necessary:

```bash
sudo apt install -y netcat-openbsd
```

Inspect network interfaces and routes:

```bash
ip -br addr
ip route
```

Inspect firewall rules and listening ports:

```bash
sudo ufw status verbose
sudo ss -tulnp
```

Run listening-port checks on the appropriate
receiving machine.

See [Getting Started](getting-started.html)
and [Testing](testing.html) for additional troubleshooting.

---

## Security Considerations

Normalized security events may contain sensitive
network, authentication, and system information.

| Destination | Security Considerations |
| --- | --- |
| Splunk | HTTPS and server certificate verification |
| Wazuh | File permissions and Wazuh communication security |
| Graylog | Current GELF UDP transport is unencrypted |
| Local Storage | File and directory access permissions |

Recommended practices:

- Keep credentials and authentication tokens private.
- Use HTTPS with trusted certificates for Splunk.
- Restrict firewall access to authorized hosts.
- Avoid exposing SIEM management interfaces publicly.
- Use trusted networks for unencrypted UDP forwarding.
- Restrict access to normalized event files.
- Avoid running SecBridge as root.
- Monitor storage usage and retention requirements.
- Never publish sensitive security logs or credentials.

OCSF normalization and validation do not provide
transport encryption or automatic data redaction.

Additional security hardening is planned.

## Current Limitations

- Output forwarding is sequential.
- Automatic delivery retries and persistent queues
  are not implemented.
- Splunk HEC acceptance does not guarantee indexing.
- Splunk indexer acknowledgment is not implemented.
- Wazuh requires an external log collector.
- Wazuh may require custom rules to generate alerts.
- Graylog supports UDP only, without encryption
  or guaranteed delivery.
- Additional SIEM processing may be required to
  extract nested OCSF fields.
- Automatic JSONL file retention and rotation
  are not implemented.
- Automatic sensitive information redaction
  is not implemented.
- Simultaneous delivery to all three SIEMs
  has not been verified.
- Production-scale throughput has not been established.

See [Development](development.html) for planned improvements.
