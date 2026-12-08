
---
title: Inputs
layout: default
---

# Inputs

SecBridge supports multiple security log sources.
Each input can be enabled or disabled independently
through the configuration file.

## Supported Inputs

| Input | Supported Events | Format |
| --- | --- | --- |
| Suricata | Flow, Alert, DNS | JSON |
| Zeek | Connection, DNS, HTTP | JSON |
| Syslog | Authentication, Sudo, System | Text |

---

## Suricata

Suricata is an open-source network intrusion detection,
intrusion prevention, and network monitoring tool.

SecBridge reads supported events from Suricata's
EVE JSON log file.

### 1. Install Suricata

On Ubuntu:

```bash
sudo apt update
sudo apt install -y suricata
```

Verify the installation.

```bash
suricata --version
```

### 2. Configure Suricata

Open the Suricata configuration file.

```bash
sudo nano /etc/suricata/suricata.yaml
```

Verify that EVE JSON logging is enabled and includes
the following event types:

- alert
- flow
- dns

The default EVE JSON log location is:

```text
/var/log/suricata/eve.json
```

Identify the available network interfaces.

```bash
ip -br addr
```

Configure Suricata to monitor the appropriate network
interface in its configuration file.

Test the configuration.

```bash
sudo suricata -T -c /etc/suricata/suricata.yaml
```

### 3. Start Suricata

```bash
sudo systemctl enable --now suricata
sudo systemctl restart suricata
```

Verify that Suricata is running.

```bash
sudo systemctl status suricata
```

### 4. Configure File Permissions

Check the log file permissions.

```bash
ls -l /var/log/suricata/eve.json
```

If the log file is owned by the suricata group,
add the current user to that group.

```bash
sudo usermod -aG suricata "$USER"
```

Log out and log back in to apply the group change.

Verify that the log file is readable.

```bash
test -r /var/log/suricata/eve.json && echo "Readable"
```

Group ownership may vary depending on the installation.

### 5. Connect Suricata to SecBridge

Open the SecBridge configuration file.

```bash
nano config/config.yaml
```

Under the inputs section, configure Suricata.

```yaml
suricata:
  enabled: true
  path: /var/log/suricata/eve.json
```

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

### 6. Generate Test Events

From another terminal, generate network activity.

Install DNS utilities if needed.

```bash
sudo apt install -y dnsutils
```

Generate DNS activity.

```bash
dig example.com
```

Generate network traffic.

```bash
curl https://example.com
```

Suricata alerts depend on the installed detection
rules and observed network traffic.

Verify that detection rules are installed.

```bash
sudo suricata-update
sudo systemctl restart suricata
```

Only generate test traffic on authorized networks.

### 7. Verify Events

Monitor Suricata's raw log file.

```bash
tail -f /var/log/suricata/eve.json
```

If SecBridge local storage is enabled, monitor
the normalized events.

```bash
tail -f data/normalized.jsonl
```

Flow events may appear after a connection ends
or the flow expires.

### Additional Resources

- [Suricata Website](https://suricata.io/)
- [Suricata Documentation](https://docs.suricata.io/)

---

## Zeek

Zeek is an open-source network security monitoring
tool that generates detailed logs about network activity.

SecBridge supports the following Zeek log files:

| Log File | Event Type |
| --- | --- |
| conn.log | Network connections |
| dns.log | DNS activity |
| http.log | HTTP activity |

### 1. Install Zeek

Install Zeek using the official installation instructions
for the operating system and distribution version.

[Zeek Installation Documentation](https://docs.zeek.org/en/current/install.html)

Verify the installation.

```bash
/opt/zeek/bin/zeek --version
```

The installation directory may vary.

### 2. Configure the Network Interface

Identify the available network interfaces.

```bash
ip -br addr
```

For a standard standalone ZeekControl installation,
open the node configuration file.

```bash
sudo nano /opt/zeek/etc/node.cfg
```

Configure the standalone node to monitor the
appropriate network interface.

```ini
[zeek]
type=standalone
host=localhost
interface=YOUR_INTERFACE
```

Replace YOUR_INTERFACE with the actual network
interface name.

Modify the existing standalone node configuration
rather than creating a duplicate node.

### 3. Enable JSON Logging

Open the local Zeek policy file.

```bash
sudo nano /opt/zeek/share/zeek/site/local.zeek
```

Add the following line if it is not already present.

```text
@load policy/tuning/json-logs
```

SecBridge requires JSON-formatted Zeek logs.
The default tab-separated format is not supported.

### 4. Start Zeek

Check the configuration.

```bash
sudo /opt/zeek/bin/zeekctl check
```

Deploy the configuration.

```bash
sudo /opt/zeek/bin/zeekctl deploy
```

Verify that Zeek is running.

```bash
sudo /opt/zeek/bin/zeekctl status
```

### 5. Verify Log Files

The default log directory for this installation is:

```text
/opt/zeek/logs/current/
```

List the available log files.

```bash
ls -l /opt/zeek/logs/current/
```

Check whether the current user can read the logs.

```bash
test -r /opt/zeek/logs/current/conn.log && echo "Readable"
```

If the installation uses a zeek group, the user
may need to be added to that group.

```bash
sudo usermod -aG zeek "$USER"
```

Verify the actual group ownership before making
permission changes.

Log out and log back in after changing groups.

### 6. Connect Zeek to SecBridge

Open the SecBridge configuration file.

```bash
nano config/config.yaml
```

Under the inputs section, configure Zeek.

```yaml
zeek:
  enabled: true
  path: /opt/zeek/logs/current/
```

The configured path must point to the directory
containing the supported Zeek log files.

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

### 7. Generate Test Events

Generate DNS activity.

```bash
dig example.com
```

Generate HTTP activity.

```bash
curl http://example.com
```

Generate additional network connection activity.

```bash
curl https://example.com
```

Zeek must be monitoring the interface carrying
the generated traffic.

Encrypted HTTPS traffic does not normally produce
the same HTTP request details as unencrypted HTTP.

### 8. Verify Events

Monitor the raw Zeek logs.

```bash
tail -f /opt/zeek/logs/current/conn.log
```

```bash
tail -f /opt/zeek/logs/current/dns.log
```

```bash
tail -f /opt/zeek/logs/current/http.log
```

Some log files may not exist until the corresponding
network activity is observed.

Verify normalized events in SecBridge.

```bash
tail -f data/normalized.jsonl
```

### Additional Resources

- [Zeek Website](https://zeek.org/)
- [Zeek Documentation](https://docs.zeek.org/)

---

## Syslog

Syslog is a standard mechanism for collecting and
forwarding system and application log messages.

SecBridge supports local and remote Syslog collection
through log files.

Supported event categories include:

- Authentication events.
- SSH login activity.
- PAM authentication activity.
- Sudo commands.
- General system messages.

### 1. Install Rsyslog

```bash
sudo apt update
sudo apt install -y rsyslog
```

Start and enable Rsyslog.

```bash
sudo systemctl enable --now rsyslog
```

Verify the service status.

```bash
sudo systemctl status rsyslog
```

### 2. Verify Log Files

Common Ubuntu Syslog locations include:

```text
/var/log/syslog
/var/log/auth.log
```

Check whether the files exist.

```bash
ls -l /var/log/syslog /var/log/auth.log
```

SecBridge expects supported Syslog text messages
with ISO-style timestamps.

If the installation uses a different log format,
configure Rsyslog to use RSYSLOG_FileFormat for
the files being monitored.

Validate any Rsyslog configuration changes.

```bash
sudo rsyslogd -N1
```

Restart Rsyslog after making changes.

```bash
sudo systemctl restart rsyslog
```

### 3. Configure File Permissions

On Ubuntu, access to system logs is commonly
provided through the adm group.

Verify the log file ownership before adding
the current user to the group.

```bash
sudo usermod -aG adm "$USER"
```

Log out and log back in to apply the change.

Verify that the files are readable.

```bash
test -r /var/log/syslog && echo "Syslog readable"
test -r /var/log/auth.log && echo "Auth log readable"
```

### 4. Connect Syslog to SecBridge

Open the SecBridge configuration file.

```bash
nano config/config.yaml
```

Under the inputs section, configure Syslog.

```yaml
syslog:
  enabled: true
  paths:
    - /var/log/syslog
    - /var/log/auth.log
```

Remove any paths that are not available or
are not required.

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

### 5. Generate Test Events

Generate a general system message.

```bash
logger -t secbridge_test "SecBridge Syslog test"
```

Generate sudo activity.

```bash
sudo whoami
```

Authentication events can be generated through
normal login, logout, or authorized SSH activity.

### 6. Verify Events

Monitor the raw system logs.

```bash
tail -f /var/log/syslog
```

Monitor authentication logs.

```bash
tail -f /var/log/auth.log
```

Verify normalized events.

```bash
tail -f data/normalized.jsonl
```

---

## Remote Syslog Collection

SecBridge supports remote Syslog collection using
Rsyslog as a receiver.

Remote machines forward their logs to the receiver,
which writes them to a local file monitored by SecBridge.

### Data Flow

```text
Remote Machine
      |
Rsyslog Sender
      |
 TCP or mTLS
      |
Rsyslog Receiver
      |
/var/log/secbridge/remote.log
      |
   SecBridge
      |
OCSF Normalization and Validation
      |
Enabled Outputs
```

### Supported Transport Methods

| Method | Default Port | Encryption |
| --- | --- | --- |
| TCP | 5514 | No |
| Mutual TLS | 6514 | Yes |

Mutual TLS is recommended for remote collection
because it encrypts traffic and authenticates
the sender and receiver.

### 1. Configure the Receiver

On the machine receiving remote Syslog events,
run the receiver setup script.

```bash
sudo bash scripts/setup_rsyslog_receiver.sh
```

Follow the interactive configuration prompts.

### 2. Configure the Sender

On the remote machine generating the logs,
run the sender setup script.

```bash
sudo bash scripts/setup_rsyslog_sender.sh
```

The setup scripts must be available on the
appropriate machines.

When using mutual TLS, certificate enrollment
must be completed before forwarding can begin.

See the [Scripts](scripts.html) page for the complete
sender, receiver, and certificate enrollment procedure.

### 3. Configure the Firewall

On the receiving machine, check the firewall status.

```bash
sudo ufw status verbose
```

For standard TCP forwarding:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 5514 proto tcp
```

For encrypted Syslog forwarding:

```bash
sudo ufw allow from TRUSTED_SENDER_IP to any port 6514 proto tcp
```

Replace TRUSTED_SENDER_IP with the authorized
sender's IP address.

Only allow the port required by the selected
transport method.

For additional firewall instructions, see
[Getting Started](getting-started.html).

### 4. Connect Remote Syslog to SecBridge

On the SecBridge machine, open the configuration.

```bash
nano config/config.yaml
```

Add the remote log file under the Syslog input.

```yaml
syslog:
  enabled: true
  paths:
    - /var/log/secbridge/remote.log
```

Local log paths can also be included if needed.

Verify that the SecBridge user has permission
to read the remote log file.

```bash
ls -l /var/log/secbridge/remote.log
```

Start SecBridge.

```bash
source .venv/bin/activate
python src/secbridge.py
```

### 5. Generate a Remote Test Event

On the remote sender:

```bash
logger -t secbridge_test "Remote Syslog test"
```

On the receiver, verify that the message arrives.

```bash
tail -f /var/log/secbridge/remote.log
```

On the SecBridge machine, verify that the event
has been normalized.

```bash
tail -f data/normalized.jsonl
```

### Additional Resources

- [Rsyslog Website](https://www.rsyslog.com/)
- [Rsyslog Documentation](https://www.rsyslog.com/doc/)

---

## Input Troubleshooting

| Problem | Possible Solution |
| --- | --- |
| Permission denied | Verify file ownership and user groups |
| Suricata produces no logs | Check service status and network interface |
| Suricata produces no alerts | Verify detection rules and monitored traffic |
| Zeek produces no logs | Check ZeekControl status and network interface |
| Zeek events are not processed | Verify JSON logging is enabled |
| Syslog events are not processed | Verify log paths and timestamp format |
| Remote logs are not received | Check sender, receiver, network, and firewall |
| Mutual TLS connection fails | Check certificates, hostnames, and CA trust |
| No normalized events appear | Check enabled inputs and OCSF validation |

Useful diagnostic commands:

```bash
sudo systemctl status suricata
sudo systemctl status rsyslog
sudo /opt/zeek/bin/zeekctl status
sudo ss -tulnp
sudo ufw status verbose
```

Only run commands for installed and configured services.

For more troubleshooting instructions, see
[Getting Started](getting-started.html).

## Current Limitations

- Suricata supports flow, alert, and DNS events.
- Zeek supports connection, DNS, and HTTP events.
- Zeek logs must use JSON formatting.
- Syslog requires supported text formatting.
- Native NetFlow and IPFIX ingestion are not implemented.
- Generic JSON and CEF inputs are not implemented.
- Dedicated LDAP, Active Directory, and cloud
  authentication mappings are not implemented.
- Previously recorded log entries are not automatically
  replayed when SecBridge starts.

Additional input sources and event mappings are
planned for future development.
