---
title: Wazuh
layout: default
---

# Wazuh Integration

SecBridge writes validated OCSF events to a JSONL file
monitored by the Wazuh log collector.

A Wazuh agent or manager must be installed on the
machine containing the output file.

## 1. Configure SecBridge

Update the `outputs` section in `config/config.yaml`.

```yaml
outputs:
  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl
```

| Field | Description |
| --- | --- |
| `enabled` | Enable Wazuh forwarding |
| `path` | JSONL file monitored by Wazuh |

Use separate files for local storage and Wazuh output
to avoid duplicate writes.

## 2. Determine the Output Path

From the SecBridge project directory, run:

```bash
mkdir -p data
realpath data/wazuh_events.jsonl
```

Example output:

```text
/home/user/SecBridge/data/wazuh_events.jsonl
```

Use the absolute path returned by the command when
configuring Wazuh.

## 3. Configure the Wazuh Log Collector

Open the Wazuh configuration on the machine running
SecBridge.

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Add the following inside an existing `ossec_config`
section.

```xml
<localfile>
  <log_format>json</log_format>
  <location>/home/user/SecBridge/data/wazuh_events.jsonl</location>
</localfile>
```

Replace the example location with your actual output path.

SecBridge writes the file with permissions of `600`.
Ensure the Wazuh log collector can access the file
and its parent directories.

## 4. Enable Wazuh Archives

Wazuh distinguishes between collected events and alerts.

| Index Pattern | Purpose |
| --- | --- |
| `wazuh-archives-*` | Collected events |
| `wazuh-alerts-*` | Events that generate alerts |

To make collected OCSF events searchable regardless of
whether they generate alerts, enable JSON archives on
the Wazuh manager.

```bash
sudo nano /var/ossec/etc/ossec.conf
```

Update the existing `global` section.

```xml
<logall_json>yes</logall_json>
```

Archive logging increases storage usage.

## 5. Enable Archive Indexing

For Wazuh deployments using Filebeat, open the
configuration on the manager.

```bash
sudo nano /etc/filebeat/filebeat.yml
```

Update the existing Wazuh module.

```yaml
filebeat.modules:
  - module: wazuh
    alerts:
      enabled: true
    archives:
      enabled: true
```

Validate the configuration.

```bash
sudo filebeat test config
```

Restart the manager and Filebeat after successful validation.

```bash
sudo systemctl restart wazuh-manager
sudo systemctl restart filebeat
```

If SecBridge uses a separate Wazuh agent, restart
the agent on that machine.

```bash
sudo systemctl restart wazuh-agent
```

## 6. Configure Event Routing

When routing is disabled, Wazuh receives all validated
events while its output is enabled.

The following example forwards failed Syslog
authentication attempts to Wazuh.

```yaml
routing:
  enabled: true

  rules:
    - name: Failed Authentication
      filters:
        source: syslog
        event_type: authentication
        regex: 'Failed password|authentication failure'
      outputs:
        - wazuh
      store: true

  default:
    outputs: []
    store: true
```

Enable the Syslog input to use this example.

See [Event Routing](routing.html) for supported filters
and rule behavior.

## 7. Run SecBridge

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate a new event matching the configured routing rules.

A successful file write produces the following message.

```text
SecBridge: Event written for Wazuh.
```

## 8. Verify Event Collection

Check the latest event written by SecBridge.

```bash
tail -n 1 data/wazuh_events.jsonl | python3 -m json.tool
```

Confirm that Wazuh is monitoring the file.

```bash
sudo grep 'wazuh_events.jsonl' /var/ossec/logs/ossec.log | tail
```

Check collected events on the Wazuh manager.

```bash
sudo grep 'wazuh_events.jsonl' /var/ossec/logs/archives/archives.json | tail
```

## 9. Verify Events in Wazuh Dashboard

Open **Discover** and select the `wazuh-archives-*`
index pattern.

Create the index pattern if necessary using `timestamp`
as the time field.

Select a time range containing the generated events.

### SecBridge Events

Replace the example path with your configured location.

```text
location: "/home/user/SecBridge/data/wazuh_events.jsonl"
```

### Authentication Events

```text
data.class_uid: "3002"
```

### Failed Authentication Events

```text
data.class_uid: "3002" AND data.status_id: "2"
```

### Events by Input Source

```text
data.metadata.product.name: "Syslog"
```

Expand an event to inspect its normalized OCSF fields.

## Integration Testing

Run the Wazuh integration test to verify event
collection and archive indexing.

```bash
bash tests/integration/test_wazuh.sh
```

## Troubleshooting

| Problem | Check |
| --- | --- |
| Output file missing | Check output settings and routing rules |
| File not monitored | Verify the absolute path in `ossec.conf` |
| Archives empty | Verify `logall_json` is enabled |
| Events missing from Discover | Check Filebeat, index pattern, and time range |
| Events missing from alerts | Verify that a Wazuh detection rule matches |

## Related Documentation

- [Configuration](configuration.html)
- [Outputs](outputs.html)
- [Event Routing](routing.html)
- [Testing](testing.html)
