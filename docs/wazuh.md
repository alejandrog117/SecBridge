---
title: Wazuh
layout: default
---

# Wazuh Integration

SecBridge integrates with Wazuh by writing validated
OCSF events to a JSONL file monitored by a Wazuh
agent or manager log collector.

## Requirements

- A running Wazuh installation.
- A Wazuh agent or manager on the SecBridge machine.
- At least one enabled SecBridge input.
- Read access to the Wazuh output file.

For installation instructions, see the official
[Wazuh Installation Guide](https://documentation.wazuh.com/current/installation-guide/index.html).

Complete the [Getting Started](getting-started.html)
instructions before continuing.

## Data Flow

```text
SecBridge
    |
Validated OCSF Event
    |
Wazuh JSONL Output
    |
Wazuh Log Collector
    |
Wazuh Manager
    |
Filebeat
    |
Wazuh Indexer
    |
Wazuh Dashboard
```

SecBridge does not communicate directly with the
Wazuh API or indexer during normal operation.

## Deployment Options

| Deployment | Description |
| --- | --- |
| Local Manager | SecBridge runs on the Wazuh manager machine. |
| Remote Manager | SecBridge runs on a machine with a Wazuh agent connected to a remote manager. |

For remote deployments, the Wazuh agent must be
installed, enrolled, and connected to the manager.

## 1. Configure SecBridge

Open the configuration file:

```bash
nano config/config.yaml
```

Update the Wazuh settings under `outputs`:

```yaml
outputs:
  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl
```

Preserve the remaining configuration sections.

### Configuration Fields

| Field | Required | Default | Description |
| --- | --- | --- | --- |
| `enabled` | Yes, to activate | — | Enables the Wazuh output |
| `path` | No | data/wazuh_events.jsonl | JSONL output file |

The Wazuh output operates independently of
optional local storage.

Use separate file paths for Wazuh output and
local storage to avoid duplicate writes.

## 2. Determine the Output Path

From the SecBridge project directory:

```bash
realpath data/wazuh_events.jsonl
```

Copy the resulting absolute path.

If the file has not been created, start SecBridge
and generate a supported event.

SecBridge creates the output file automatically
when writing an event.

## 3. Configure the Wazuh Log Collector

On the machine containing the JSONL file:

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Add the following inside an existing
`ossec_config` section:

```xml
<localfile>
  <log_format>json</log_format>
  <location>/absolute/path/to/SecBridge/data/wazuh_events.jsonl</location>
</localfile>
```

Replace the example location with the absolute
path determined in the previous step.

SecBridge writes the file with restricted
permissions of `600`.

Ensure the Wazuh log collector can read the file
and access its parent directories.

Do not make security logs publicly readable.

## 4. Enable Wazuh Archives

Not every collected event generates a Wazuh alert.

To retain all collected events, enable JSON archive
logging on the Wazuh manager.

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Inside the existing `global` section, configure:

```xml
<logall_json>yes</logall_json>
```

Modify the existing setting if it is already present.

| Data Type | Description |
| --- | --- |
| Archives | All collected events retained by archive logging |
| Alerts | Events matching Wazuh detection rules and alert thresholds |

Additional Wazuh rules may be required to generate
alerts from specific OCSF events.

Archive logging increases storage usage and may
retain sensitive information.

## 5. Enable Archive Indexing

For standard Wazuh deployments using Filebeat,
open the Filebeat configuration on the manager:

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Locate the existing Wazuh module and enable archives:

```yaml
filebeat.modules:
  - module: wazuh
    alerts:
      enabled: true
    archives:
      enabled: true
```

Modify the existing module rather than creating
a duplicate configuration.

Validate the configuration:

```bash
sudo filebeat test config
```

Resolve configuration errors before continuing.

## 6. Restart Services

On the Wazuh manager:

```bash
sudo systemctl restart wazuh-manager
sudo systemctl restart filebeat
```

For remote agent deployments, restart the agent
on the SecBridge machine:

```bash
sudo systemctl restart wazuh-agent
```

Only restart services installed on the
corresponding machine.

## 7. Run SecBridge

From the SecBridge project directory:

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate new events using an enabled input.

For example, if Syslog is enabled:

```bash
logger -t secbridge_test "Wazuh integration test"
```

See [Inputs](inputs.html) for additional
event generation examples.

A successful write produces the following message:

```text
SecBridge: Event written for Wazuh.
```

This confirms that SecBridge wrote the event
to the JSONL file, not that Wazuh indexed it.

## 8. Verify Event Collection

Monitor the Wazuh output file:

```bash
tail -n 0 -F data/wazuh_events.jsonl
```

On the Wazuh manager, monitor collected archives:

```bash
sudo tail -n 0 -F /var/ossec/logs/archives/archives.json
```

Generate new events and verify that they appear
in both files.

JSON archive logging must be enabled.

## 9. Verify Events in Wazuh Dashboard

Open the Wazuh Dashboard using the server's
configured address.

For a default local installation:

```text
https://localhost
```

Navigate to Discover or the corresponding
data exploration interface.

Create an index pattern or data view if necessary:

```text
wazuh-archives-*
```

Select `timestamp` as the time field and choose
a time range containing the generated events.

### OCSF Fields

Depending on the Wazuh configuration, normalized
fields may appear under the `data` object.

| Field | Description |
| --- | --- |
| data.class_uid | OCSF event class |
| data.category_uid | OCSF event category |
| data.activity_id | Activity identifier |
| data.type_uid | Event type |
| data.severity_id | Event severity |
| data.metadata.product.name | Original log source |
| data.metadata.version | OCSF version |

Inspect an indexed event to confirm field names
before using the following searches.

### Filter by Input Source

```text
data.metadata.product.name: "Suricata"
```

Replace `Suricata` with `Zeek` or `Syslog`
as needed.

### Filter by OCSF Class

The following example displays DNS events:

```text
data.class_uid: 4003
```

### Verify OCSF Version

```text
data.metadata.version: "1.7.0"
```

Field names and query syntax may vary depending
on the Wazuh configuration.

## Integration Testing

SecBridge includes a Wazuh integration test:

```bash
bash tests/integration/test_wazuh.sh
```

The test requires a configured Wazuh log collector,
a monitored JSONL file, archive indexing, and
authorized indexer access.

See [Testing](testing.html) for complete
test configuration and execution instructions.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Output file is empty | Verify enabled inputs, output settings, and validation results. |
| Wazuh cannot read the file | Verify file and directory access. |
| Agent is disconnected | Verify agent enrollment and manager connectivity. |
| Events missing from archives | Check the log collector and archive settings. |
| Archives are not searchable | Check Filebeat and indexer status. |
| Events do not generate alerts | Review Wazuh rules and decoders. |
| Search fields are missing | Inspect the indexed JSON structure. |

Review Wazuh logs if collection fails:

```bash
sudo tail -n 50 /var/ossec/logs/ossec.log
```

Restart SecBridge after modifying its configuration.

## Security and Limitations

- Restrict access to the Wazuh output file.
- Monitor JSONL and archive storage usage.
- Automatic output file rotation is not implemented.
- SecBridge does not directly verify Wazuh indexing.
- Wazuh alert generation depends on its detection rules.

## Related Documentation

- [Outputs](outputs.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Testing](testing.html)
