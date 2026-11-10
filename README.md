# SecBridge

**A Modular Security Log Connector Using OCSF**

SecBridge is a Python-based cybersecurity project developed for CSC 499 Senior Design. Its purpose is to collect security logs from different sources, convert them into a standardized format using the Open Cybersecurity Schema Framework (OCSF), and forward them to Security Information and Event Management (SIEM) platforms.

The goal is to make security log integration easier by reducing the need to build separate connectors for every log source and SIEM.

## How It Works

SecBridge follows a simple process:

**Security Log Sources → SecBridge → OCSF Normalization → SIEM Platforms**

1. **Collect:** Read security events from supported log sources.
2. **Normalize:** Convert events into a common format based on OCSF.
3. **Store:** Save normalized events locally as JSON Lines (JSONL).
4. **Forward:** Send normalized events to a supported SIEM for monitoring and analysis.

## How to Use and Test SecBridge

### 1. Requirements

Before running SecBridge, you will need:

- Python 3
- Ubuntu Linux with Suricata installed
- Splunk Enterprise with HTTP Event Collector (HEC) enabled
- A valid Splunk HEC token
- Network connectivity between Ubuntu and Splunk

Currently, SecBridge supports Suricata flow events as input and Splunk Enterprise as output.

### 2. Download SecBridge

Open an Ubuntu terminal and run:

```bash
git clone https://github.com/alejandrog117/SecBridge.git
cd SecBridge/converter
```

### 3. Configure Suricata

Make sure Suricata is running:

```bash
sudo systemctl status suricata
```

Verify that Suricata is generating events:

```bash
sudo tail -f /var/log/suricata/eve.json
```

Press `Ctrl + C` to stop viewing the logs.

### 4. Configure Splunk

In Splunk Enterprise:

1. Navigate to **Settings → Data Inputs → HTTP Event Collector**.
2. Enable HEC in Global Settings.
3. Create a new HEC token.
4. Select or create an index named `secbridge`.
5. Ensure that port `8088` is accessible from Ubuntu.

### 5. Run SecBridge

From the `converter` directory, enter your Splunk HEC token:

```bash
read -rsp "Enter Splunk HEC token: " SPLUNK_HEC_TOKEN
echo
export SPLUNK_HEC_TOKEN
```

Ensure the Splunk HEC endpoint in the connector configuration points to your Splunk server's IP address and port `8088`.

Start the connector:

```bash
sudo --preserve-env=SPLUNK_HEC_TOKEN python3 secbridge.py
```

SecBridge will begin monitoring new Suricata flow events, converting them to OCSF-based JSON, and forwarding them to Splunk.

### 6. Test the Connector

Generate network traffic from another machine or VM, such as Kali Linux:

```bash
ping -c 4 <UBUNTU_IP>
```

Suricata should capture the traffic and generate flow events. Some flow records may appear after the connection ends or times out.

In the Ubuntu terminal, SecBridge should display messages such as:

```text
SecBridge: Starting connector...
SecBridge: Waiting for Suricata events...
SecBridge: Event sent to Splunk
SecBridge: Event processed successfully
```

### 7. Verify Events in Splunk

Open Splunk Enterprise and run:

```spl
index=secbridge class_uid=4001
```

Set the time range to **All time** if necessary.

If events appear with OCSF fields such as `src_endpoint`, `dst_endpoint`, and `connection_info`, the connector is successfully forwarding normalized Suricata events.

To stop SecBridge, press `Ctrl + C`.

---

**Note:** SecBridge is currently under development. Additional log sources, SIEM integrations, and configuration improvements are planned.
