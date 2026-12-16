---
title: Splunk
layout: default
---

# Splunk Integration

SecBridge forwards validated OCSF events to Splunk
using the HTTP Event Collector (HEC).

## Requirements

- A running Splunk Enterprise installation.
- An enabled HTTP Event Collector.
- A valid HEC token.
- Network connectivity between SecBridge and Splunk.
- At least one enabled SecBridge input.

For Splunk installation instructions, see the
[official Splunk documentation](https://docs.splunk.com/).

Complete the SecBridge
[Getting Started](getting-started.html) instructions
before continuing.

## Data Flow

```text
SecBridge
    |
Validated OCSF Event
    |
HTTP Event Collector
    |
Splunk Index
    |
Search & Reporting
```

## Network Ports

| Service | Default Port | Purpose |
| --- | --- | --- |
| Web Interface | 8000/TCP | Splunk configuration and searches |
| HTTP Event Collector | 8088/TCP | SecBridge event forwarding |
| Management API | 8089/TCP | Integration testing |

Only the HEC port is required for normal
SecBridge forwarding.

## 1. Create a Splunk Index

Open the Splunk web interface.

For a default local installation:

```text
http://localhost:8000
```

1. Navigate to Settings > Indexes.
2. Select New Index.
3. Enter `secbridge` as the index name.
4. Select Events as the index data type.
5. Save the index.

A different index name may be used.
Adjust the following instructions and searches accordingly.

## 2. Enable HTTP Event Collector

Navigate to:

Settings > Data Inputs > HTTP Event Collector

Open Global Settings and configure:

| Setting | Value |
| --- | --- |
| All Tokens | Enabled |
| Enable SSL | Enabled |
| HTTP Port | 8088 |

Save the settings.

## 3. Create an HEC Token

From the HTTP Event Collector page:

1. Select New Token.
2. Enter `SecBridge` as the token name.
3. Continue to the input settings.
4. Select `_json` as the source type.
5. Select `secbridge` as the default index.
6. Allow access to the `secbridge` index.
7. Review and create the token.
8. Copy the generated token.

Keep the token private. Do not include it in
configuration files, documentation, or Git commits.

## 4. Configure SecBridge

From the SecBridge project directory:

```bash
nano config/config.yaml
```

Update the Splunk settings under `outputs`:

```yaml
outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true
```

Preserve the remaining configuration sections.

### Configuration Fields

| Field | Required | Default | Description |
| --- | --- | --- | --- |
| `enabled` | Yes | None | Enables Splunk forwarding |
| `url` | Yes | None | Splunk HEC address |
| `token_env` | No | SPLUNK_HEC_TOKEN | Token environment variable |
| `verify_ssl` | No | true | HTTPS certificate verification |

Replace `localhost` with the Splunk server hostname
or IP address for remote installations.

SecBridge automatically appends the following endpoint
if it is not already present:

```text
/services/collector/event
```

Use either the base HEC address or the complete
event endpoint.

Keep certificate verification enabled and use a
trusted certificate matching the configured hostname.

Disabling verification should only be considered
in a controlled testing environment.

## 5. Configure Authentication

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Enter the HEC token without displaying it:

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

The environment variable name must match `token_env`
in the configuration file.

Run SecBridge from the same terminal.

## 6. Run SecBridge

```bash
python src/secbridge.py
```

Generate new events using an enabled input.

For example, if Syslog is enabled:

```bash
logger -t secbridge_test "Splunk integration test"
```

See [Inputs](inputs.html) for Suricata and Zeek
event generation examples.

A successful HEC response produces the following
SecBridge message:

```text
SecBridge: Event forwarded to Splunk
```

This confirms HEC acceptance but does not guarantee
that the event has been indexed.

## 7. Verify Events in Splunk

Open Search & Reporting and select an appropriate
time range.

### Display All SecBridge Events

```spl
index=secbridge source=SecBridge
```

### Display OCSF Fields

```spl
index=secbridge source=SecBridge
| spath
| table _time metadata.product.name class_uid activity_id type_uid severity_id
```

### Filter by Input Source

```spl
index=secbridge source=SecBridge
| spath
| search metadata.product.name="Suricata"
```

Replace `Suricata` with `Zeek` or `Syslog`
as needed.

### Filter by OCSF Class

The following example displays DNS events:

```spl
index=secbridge source=SecBridge
| spath
| search class_uid=4003
```

See [Inputs](inputs.html) for supported OCSF classes.

### Count Events by Source

```spl
index=secbridge source=SecBridge
| spath
| stats count by metadata.product.name
```

### Verify OCSF Version

```spl
index=secbridge source=SecBridge
| spath
| stats count by metadata.version
```

The expected OCSF version is 1.7.0.

## HEC Payload

SecBridge wraps each normalized event in an
HEC-compatible JSON payload.

| Field | Value |
| --- | --- |
| `source` | SecBridge |
| `sourcetype` | _json |
| `event` | Complete normalized OCSF event |

The HEC token is included in the HTTP Authorization
header.

The current implementation uses a 10-second
HTTP request timeout.

## Integration Testing

SecBridge includes an automated Splunk integration test.

```bash
bash tests/integration/test_splunk.sh
```

The test requires a configured Splunk installation,
HEC access, and authorized management API access.

See [Testing](testing.html) for complete test
configuration and execution instructions.

## Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Missing token | Verify the environment variable is configured. |
| Invalid token | Check the HEC token and its permissions. |
| Connection refused | Verify HEC is enabled and the port is correct. |
| Connection timeout | Check network connectivity. |
| Certificate error | Verify certificate trust and hostname. |
| No search results | Check the index, token permissions, and time range. |
| Missing OCSF fields | Verify JSON field extraction. |
| Integration test fails | Verify HEC and management API access. |

Restart SecBridge after modifying its configuration.

## Security and Limitations

- Use HTTPS with trusted certificates.
- Keep HEC tokens private.
- Restrict HEC access to authorized machines.
- Automatic delivery retries are not implemented.
- Persistent output queues are not implemented.
- Splunk indexer acknowledgment is not implemented.

After stopping SecBridge, remove the token from
the current shell when it is no longer needed:

```bash
unset SPLUNK_HEC_TOKEN
```

## Related Documentation

- [Outputs](outputs.html)
- [Configuration](configuration.html)
- [Inputs](inputs.html)
- [Testing](testing.html)
