## Overview

This folder contains testing scripts for SecBridge, a modular security log connector that converts security events into Open Cybersecurity Schema Framework (OCSF) format.

The Quick Demo automatically generates simulated Suricata events and tests SecBridge's conversion and basic validation functionality.

**No Suricata or Splunk installation is required.**

## Requirements

- Python 3
- SecBridge repository
- No additional Python packages required

## How to Run

### 1. Clone the Repository

```bash
git clone https://github.com/alejandrog117/SecBridge.git
```

### 2. Navigate to the Project

```bash
cd SecBridge
```

### 3. Run the Test Script

```bash
python3 tests/test_secbridge.py
```

## What the Script Tests

The script generates three simulated Suricata event types:

| Event Type | Description | OCSF Class UID |
|------------|-------------|----------------|
| Flow | Network communication activity | 4001 |
| Alert | Security detection event | 2004 |
| DNS | DNS query activity | 4003 |

For each event, the script:

1. Generates a simulated Suricata event.
2. Converts the event into OCSF format.
3. Validates the converted event.
4. Displays whether the test passed or failed.

## Expected Output

```text
SecBridge: Generating simulated Suricata events...

SecBridge: Basic validation passed!
PASS: Flow

SecBridge: Basic validation passed!
PASS: Alert

SecBridge: Basic validation passed!
PASS: DNS

SecBridge Test Results: 3/3 passed
```

## Understanding the Results

- **PASS:** The event was converted and passed basic validation.
- **FAIL:** The event failed conversion or validation.
- **3/3 passed:** All three tests completed successfully.

The current validator checks selected required fields, data types, and OCSF classifications. Passing does not guarantee full OCSF 1.7.0 schema compliance.
