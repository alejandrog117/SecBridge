
---
title: Configuration
layout: default
---

# Configuration

SecBridge uses a YAML configuration file to manage
inputs, outputs, and local storage.

Users can enable or disable individual integrations
without modifying the Python source code.

Multiple inputs and outputs can operate simultaneously,
allowing users to configure SecBridge according to
their environment.

## Configuration Files

| File | Purpose |
| --- | --- |
| `config/config.example.yaml` | Example configuration provided with SecBridge |
| `config/config.yaml` | User-specific configuration |

Create a local configuration file if one does not
already exist.

```bash
cp -n config/config.example.yaml config/config.yaml
```

The `-n` option prevents an existing configuration
file from being overwritten.

Open the configuration file.

```bash
nano config/config.yaml
```

The local configuration file is excluded from Git
to prevent user-specific settings from being committed
to the repository.

Do not place authentication tokens, passwords,
or private keys directly in configuration files.

## Configuration Structure

The configuration is divided into three main sections.

| Section | Purpose |
| --- | --- |
| `inputs` | Controls which security logs are collected |
| `storage` | Controls optional local storage |
| `outputs` | Controls forwarding to supported SIEM platforms |

Each supported integration has its own configuration
settings.

Boolean settings use `true` or `false`.

Use spaces rather than tabs for YAML indentation.

## Example Configuration

The following configuration is provided with SecBridge.

```yaml
# SecBridge Configuration
# Example configuration - no credentials stored here

inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: true
    path: /opt/zeek/logs/current/

  syslog:
    enabled: false
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      # Optional: requires remote Rsyslog receiver setup
      # - /var/log/secbridge/remote.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  # Requires a configured Wazuh agent or manager log collector
  wazuh:
    enabled: false
    path: data/wazuh_events.jsonl

  graylog:
    enabled: false
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

The example configuration enables Suricata, Zeek,
and local storage.

Syslog and all SIEM outputs are disabled by default
in the example configuration.

Adjust these settings according to the security
tools and destinations available in your environment.

## Input Configuration

The `inputs` section controls which security log
sources SecBridge monitors.

Multiple inputs can be enabled simultaneously.

Each enabled input must have a valid log location
that is readable by the user running SecBridge.

### Suricata

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `true` | Enables or disables Suricata collection |
| `path` | `/var/log/suricata/eve.json` | Location of the Suricata EVE JSON file |

Example:

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json
```

Suricata must be configured to generate EVE JSON logs.

SecBridge currently supports the following
Suricata event types:

- Flow.
- Alert.
- DNS.

Verify that the configured file exists.

```bash
ls -l /var/log/suricata/eve.json
```

Verify that the current user can read the file.

```bash
test -r /var/log/suricata/eve.json && echo "Readable"
```

### Zeek

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `true` | Enables or disables Zeek collection |
| `path` | `/opt/zeek/logs/current/` | Directory containing Zeek log files |

Example:

```yaml
inputs:
  zeek:
    enabled: true
    path: /opt/zeek/logs/current/
```

SecBridge monitors the following Zeek log files:

- `conn.log`
- `dns.log`
- `http.log`

Zeek must be configured to generate JSON logs.

The configured path must point to the directory
containing the supported log files, rather than
an individual log file.

Verify the directory contents.

```bash
ls -l /opt/zeek/logs/current/
```

Log locations may vary depending on the Zeek
installation.

### Syslog

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `false` | Enables or disables Syslog collection |
| `paths` | List of log files | Specifies the Syslog files to monitor |

Example:

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
```

Multiple Syslog files can be monitored simultaneously.

SecBridge currently supports the following
Syslog event types:

- Authentication.
- Sudo.
- General system events.

The configured files must contain a supported
Syslog format.

### Remote Syslog Collection

For remote Syslog collection, add the receiver's
log file to the list.

```yaml
inputs:
  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log
      - /var/log/secbridge/remote.log
```

Remote Syslog collection requires a configured
Rsyslog receiver.

SecBridge does not directly listen for incoming
Syslog network connections.

Rsyslog receives remote events and writes them
to a local file monitored by SecBridge.

Only include log paths that are available
in your environment.

See [Inputs](inputs.html) and [Scripts](scripts.html)
for setup instructions.

## Local Storage Configuration

The `storage` section controls whether validated
OCSF events are saved locally.

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `true` | Enables or disables local storage |
| `path` | `data/normalized.jsonl` | Location of the normalized JSONL file |

### Enable Local Storage

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

Validated events are appended to the configured
JSONL file.

Each line contains an individual JSON object.

### Disable Local Storage

```yaml
storage:
  enabled: false
  path: data/normalized.jsonl
```

Disabling local storage does not prevent events
from being forwarded to enabled SIEM outputs.

It also does not delete previously stored events.

The Wazuh output uses a separate JSONL file and
is controlled independently.

Avoid configuring local storage and Wazuh to
write to the same file, as this may result in
duplicate events.

Automatic storage retention and file rotation
are not currently implemented.

Monitor available disk space when local storage
is enabled.

## Output Configuration

The `outputs` section controls where validated
OCSF events are forwarded.

Multiple outputs can be enabled simultaneously.

Each output must be configured according to
the requirements of its destination.

### Splunk

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `false` | Enables or disables Splunk forwarding |
| `url` | `https://localhost:8088` | Splunk HTTP Event Collector address |
| `token_env` | `SPLUNK_HEC_TOKEN` | Name of the environment variable containing the HEC token |
| `verify_ssl` | `true` | Enables or disables certificate verification |

Example:

```yaml
outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true
```

Replace localhost with the Splunk server's hostname
or IP address if Splunk is installed remotely.

SecBridge automatically adds the HEC event endpoint
when it is not included in the URL.

The complete event endpoint is:

```text
https://localhost:8088/services/collector/event
```

The HEC token must be available through the
environment variable specified by `token_env`.

The `token_env` setting contains the variable name,
not the actual authentication token.

Use HTTPS and keep certificate verification enabled.

The hostname or IP address in the URL must match
the receiving server's certificate when certificate
verification is enabled.

Disabling certificate verification removes an
important security protection and should not be
used in production environments.

### Wazuh

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `false` | Enables or disables the Wazuh output |
| `path` | `data/wazuh_events.jsonl` | JSONL file monitored by the Wazuh log collector |

Example:

```yaml
outputs:
  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl
```

Wazuh must be configured to monitor this file
using an agent or manager log collector.

SecBridge does not forward events directly to
the Wazuh API or indexer during normal operation.

The user running SecBridge must have permission
to write to the configured file.

The Wazuh log collector must have permission
to read the file.

When configuring the Wazuh log collector,
use the complete absolute path to the JSONL file.

Determine the absolute path from the SecBridge
project directory.

```bash
realpath data/wazuh_events.jsonl
```

The path must match the file location monitored
by Wazuh.

### Graylog

| Setting | Example Value | Description |
| --- | --- | --- |
| `enabled` | `false` | Enables or disables Graylog forwarding |
| `host` | `localhost` | Graylog server hostname or IP address |
| `port` | `12201` | GELF input listening port |
| `protocol` | `udp` | Transport protocol, currently UDP only |
| `compression` | `true` | Enables GELF message compression |
| `chunking` | `true` | Allows large GELF messages to be split into chunks |

Example:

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

Graylog must have a GELF UDP input configured
to receive events on the specified port.

The `host` setting should contain a hostname
or IP address, not a complete HTTP or HTTPS URL.

#### Compression

Compression reduces the size of GELF messages
before transmission.

To disable compression:

```yaml
compression: false
```

#### Chunking

Chunking allows larger GELF messages to be
divided into smaller UDP packets.

To disable chunking:

```yaml
chunking: false
```

Disabling chunking may prevent oversized messages
from being forwarded successfully.

Compression and chunking do not provide encryption.

UDP does not provide encryption, delivery
confirmation, or guaranteed event delivery.

For SIEM connection instructions, see
[Outputs](outputs.html).

## Environment Variables

SecBridge uses an environment variable to store
the Splunk HEC token instead of placing it
directly in the YAML configuration file.

The default environment variable is:

```text
SPLUNK_HEC_TOKEN
```

Activate the virtual environment.

```bash
source .venv/bin/activate
```

Enter the token without displaying it in the terminal.

```bash
read -rsp "Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Verify that the variable contains a value without
displaying the actual token.

```bash
if [ -n "$SPLUNK_HEC_TOKEN" ]; then
    echo "Splunk HEC token is configured."
else
    echo "Splunk HEC token is missing."
fi
```

Run SecBridge from the same terminal.

```bash
python src/secbridge.py
```

The exported environment variable is available
to SecBridge when it starts from the current shell.

A newly opened terminal does not automatically
inherit variables from a separate terminal session.

Enter the token again when necessary.

### Custom Environment Variable Names

A different environment variable name can be
specified in the configuration.

```yaml
outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SECBRIDGE_SPLUNK_TOKEN
    verify_ssl: true
```

The exported variable must match the configured name.

```bash
read -rsp "Splunk HEC token: " SECBRIDGE_SPLUNK_TOKEN
echo
export SECBRIDGE_SPLUNK_TOKEN
```

### Remove an Environment Variable

To remove the default token environment variable:

```bash
unset SPLUNK_HEC_TOKEN
```

Do not commit authentication tokens, passwords,
private keys, or other credentials to GitHub.

Avoid displaying credentials in screenshots,
terminal output, or documentation.

## File Paths

SecBridge supports absolute and relative file paths.

### Absolute Paths

An absolute path specifies the complete location
of a file or directory.

Examples:

```text
/var/log/suricata/eve.json
/opt/zeek/logs/current/
/var/log/auth.log
```

Absolute paths are useful for security logs
located outside the SecBridge project directory.

### Relative Paths

A relative path is resolved from the SecBridge
project directory.

Examples:

```text
data/normalized.jsonl
data/wazuh_events.jsonl
```

Ensure the user running SecBridge has the necessary
permissions to access configured paths.

Input paths require read access.

Storage and file-based output locations require
write access.

## Using a Custom Configuration

By default, SecBridge uses `config/config.yaml`
when it exists.

If the local configuration does not exist,
SecBridge uses `config/config.example.yaml`.

### Default Configuration

```bash
python src/secbridge.py
```

### Explicit Configuration

```bash
python src/secbridge.py --config config/config.yaml
```

### Alternative Configuration

```bash
python src/secbridge.py --config /path/to/config.yaml
```

Separate configuration files can be created
for different environments, testing scenarios,
or destination combinations.

Restart SecBridge after modifying its configuration
for the changes to take effect.

Configuration changes are not automatically
reloaded while SecBridge is running.

## Common Configuration Examples

The following examples demonstrate different
ways to configure SecBridge.

Adjust the log paths and destination addresses
according to your environment.

### Example 1: Local Storage Only

This configuration collects Suricata events
and stores validated events locally without
forwarding them to a SIEM.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: false
    path: /opt/zeek/logs/current/

  syslog:
    enabled: false
    paths:
      - /var/log/syslog
      - /var/log/auth.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false

  wazuh:
    enabled: false

  graylog:
    enabled: false
```

This configuration is useful for testing
normalization and validation without requiring
a configured SIEM.

### Example 2: Syslog Only

This configuration collects local Syslog events
and stores validated events locally.

```yaml
inputs:
  suricata:
    enabled: false

  zeek:
    enabled: false

  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: false

  wazuh:
    enabled: false

  graylog:
    enabled: false
```

This configuration is useful when Suricata
and Zeek are not installed.

### Example 3: Splunk Without Local Storage

The following settings enable Splunk forwarding
while disabling optional local storage.

Update these sections in an existing configuration
with at least one enabled input.

```yaml
storage:
  enabled: false
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: false

  graylog:
    enabled: false
```

The Splunk HEC token must be configured
before starting SecBridge.

### Example 4: Multiple Inputs and Outputs

This configuration enables all currently
supported inputs and SIEM outputs.

```yaml
inputs:
  suricata:
    enabled: true
    path: /var/log/suricata/eve.json

  zeek:
    enabled: true
    path: /opt/zeek/logs/current/

  syslog:
    enabled: true
    paths:
      - /var/log/syslog
      - /var/log/auth.log

storage:
  enabled: true
  path: data/normalized.jsonl

outputs:
  splunk:
    enabled: true
    url: https://localhost:8088
    token_env: SPLUNK_HEC_TOKEN
    verify_ssl: true

  wazuh:
    enabled: true
    path: data/wazuh_events.jsonl

  graylog:
    enabled: true
    host: localhost
    port: 12201
    protocol: udp
    compression: true
    chunking: true
```

This configuration requires all enabled inputs
and destinations to be installed and configured.

Replace localhost with the appropriate destination
address when using remote SIEM platforms.

Multiple outputs are supported by the architecture,
but this example does not establish that every
possible deployment combination has been tested.

## Configuration Validation

Before starting SecBridge, verify that the
configuration contains valid YAML.

Activate the virtual environment.

```bash
source .venv/bin/activate
```

Check the YAML syntax using PyYAML.

```bash
python -c "import yaml; yaml.safe_load(open('config/config.yaml')); print('YAML syntax is valid.')"
```

This command checks whether the file can be
parsed as YAML.

It does not verify that every setting is supported,
that required values are present, or that configured
services and file paths are available.

Run the automated project tests to verify the
connector's implementation.

```bash
python -m pytest -v --cov=src --cov-report=term-missing --cov-fail-under=100
```

The automated tests do not verify the connectivity
or correctness of every user-specific configuration.

After checking the configuration, start SecBridge.

```bash
python src/secbridge.py --config config/config.yaml
```

Generate new security events and verify that
they appear in the configured destinations.

## Configuration Recommendations

- Enable only the inputs and outputs being used.
- Configure at least one supported input.
- Enable local storage or at least one SIEM output.
- Use HTTPS for Splunk forwarding.
- Keep certificate verification enabled.
- Store credentials in environment variables.
- Verify log paths and file permissions.
- Use authorized and trusted destination addresses.
- Keep sensitive configuration files out of Git.
- Enable local storage when testing new integrations.
- Use separate files for local storage and Wazuh output.
- Use spaces instead of tabs for YAML indentation.
- Monitor available disk space.
- Restart SecBridge after changing its configuration.

## Troubleshooting

### Invalid YAML

If SecBridge fails to load its configuration:

- Check YAML indentation.
- Verify that setting names are correct.
- Check that required sections are present.
- Use true or false for Boolean settings.
- Ensure lists are correctly formatted.
- Check for missing colons.

Incorrect:

```yaml
storage:
enabled: true
path: data/normalized.jsonl
```

Correct:

```yaml
storage:
  enabled: true
  path: data/normalized.jsonl
```

### Missing Log Files

Verify that the configured input paths exist.

```bash
ls -l /var/log/suricata/eve.json
ls -l /opt/zeek/logs/current/
ls -l /var/log/syslog
ls -l /var/log/auth.log
```

Only check paths associated with enabled inputs.

Verify that the relevant security tool is running
and producing supported log formats.

### Permission Errors

Check the current user's groups.

```bash
groups
```

Check the permissions of the configured files
and directories.

Do not grant unrestricted permissions to
security log files.

See [Getting Started](getting-started.html)
for permission troubleshooting instructions.

### Missing Splunk Token

Verify that the configured environment variable
contains a value without displaying the token.

```bash
if [ -n "$SPLUNK_HEC_TOKEN" ]; then
    echo "Token is configured."
else
    echo "Token is missing."
fi
```

If a custom variable name is configured,
check that variable instead.

### Configuration Changes Not Applied

Verify that SecBridge is using the intended
configuration file.

```bash
python src/secbridge.py --config config/config.yaml
```

Stop the previous SecBridge process before
starting it with the updated configuration.

### No Events Are Stored or Forwarded

Verify that:

- At least one input is enabled.
- The input is producing new supported events.
- Configured log files are readable.
- Events pass OCSF validation.
- Local storage or a SIEM output is enabled.
- Destination settings are correct.
- Required credentials are available.
- Receiving services are running.

For additional troubleshooting, see
[Getting Started](getting-started.html).

For destination-specific troubleshooting,
see [Outputs](outputs.html).
