---
title: Splunk
layout: default
---

# Splunk Integration

SecBridge forwards validated OCSF events to Splunk
using the HTTP Event Collector (HEC).

## 1. Create a Splunk Index

Open Splunk Web at `http://localhost:8000` or your
configured Splunk address.

1. Navigate to **Settings > Indexes**.
2. Select **New Index**.
3. Enter `secbridge` as the index name.
4. Select **Events** as the data type.
5. Save the index.

## 2. Enable HTTP Event Collector

Navigate to **Settings > Data Inputs > HTTP Event Collector**
and open **Global Settings**.

| Setting | Value |
| --- | --- |
| All Tokens | Enabled |
| Enable SSL | Enabled |
| HTTP Port | 8088 |

Save the settings.

## 3. Create an HEC Token

From the HTTP Event Collector page, select **New Token**.

| Setting | Value |
| --- | --- |
| Name | SecBridge |
| Source Type | `_json` |
| Default Index | `secbridge` |
| Allowed Index | `secbridge` |

Review the settings, create the token, and copy its value.

## 4. Configure SecBridge

Update the `outputs` section in `config/config.yaml`.

```yaml
outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true
```

Replace `localhost` with the Splunk server's hostname
when running Splunk on another machine.

| Field | Description |
| --- | --- |
| `enabled` | Enable Splunk forwarding |
| `url` | Splunk HEC address |
| `token_env` | Environment variable containing the HEC token |
| `verify_ssl` | Verify HTTPS certificates |

Keep certificate verification enabled. Configure a trusted
certificate when using HTTPS.

## 5. Configure Authentication

From the SecBridge project directory, enter the HEC token
without displaying it in the terminal.

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

The environment variable name must match `token_env`.

Keep authentication tokens out of configuration files
and Git commits.

## 6. Configure Event Routing

When routing is disabled, Splunk receives all validated
events while its output is enabled.

The following example forwards Suricata alerts to Splunk
and stores all events locally when storage is enabled.

```yaml
routing:
  enabled: true

  rules:
    - name: Suricata Security Alerts
      filters:
        source: suricata
        event_type: alert
      outputs:
        - splunk
      store: true

  default:
    outputs: []
    store: true
```

Additional rules can forward events from Zeek and Syslog.

See [Event Routing](routing.html) for supported filters
and rule behavior.

## 7. Run SecBridge

Start SecBridge from the same terminal containing
the exported HEC token.

```bash
source .venv/bin/activate
python src/secbridge.py
```

Generate a new event that matches the configured
routing rules.

Successful HEC acceptance produces the following message.

```text
SecBridge: Event forwarded to Splunk
```

## 8. Verify Events in Splunk

Open **Search & Reporting** and select a time range
containing the generated events.

### All SecBridge Events

```spl
index=secbridge source="SecBridge"
```

### Display OCSF Fields

```spl
index=secbridge source="SecBridge"
| table _time metadata.product.name class_uid severity message
```

### Authentication Events

```spl
index=secbridge source="SecBridge" class_uid=3002
```

### Event Count by Source

```spl
index=secbridge source="SecBridge"
| stats count by metadata.product.name
```

## Integration Testing

Run the Splunk integration test to verify event
normalization, forwarding, and indexing.

```bash
bash tests/integration/test_splunk.sh
```

Run the live routing test to verify selective forwarding
and conditional local storage.

```bash
bash tests/integration/test_live_splunk_routing.sh
```

The routing test provides a Splunk search to confirm
that the expected events were indexed.

| Port | Purpose |
| --- | --- |
| 8000 | Splunk Web |
| 8088 | HTTP Event Collector |
| 8089 | Management API used by the indexing test |

## Troubleshooting

| Problem | Check |
| --- | --- |
| Missing token | Export the configured environment variable |
| Connection refused | Verify the HEC address, port, and global settings |
| Certificate error | Verify the server certificate and trusted CA |
| HEC rejects events | Check token permissions and allowed indexes |
| Events missing | Check routing rules, index, and search time range |

## Related Documentation

- [Configuration](configuration.html)
- [Outputs](outputs.html)
- [Event Routing](routing.html)
- [Testing](testing.html)
