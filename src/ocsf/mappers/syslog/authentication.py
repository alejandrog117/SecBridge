import re
from datetime import datetime


def map_syslog_authentication(event):
    """Convert Syslog authentication events into OCSF."""

    time_ms = int(
        datetime.fromisoformat(event["timestamp"]).timestamp() * 1000
    )

    message = event["message"]
    message_lower = message.lower()

    activity_id = 1
    status_id = 0
    username = None

    # Determine authentication activity
    if "session closed" in message_lower:
        activity_id = 2
        status_id = 1

    elif any(keyword in message_lower for keyword in (
        "accepted password",
        "accepted publickey",
        "session opened"
    )):
        status_id = 1

    elif any(keyword in message_lower for keyword in (
        "failed password",
        "authentication failure"
    )):
        status_id = 2

    # Extract SSH username
    ssh_match = re.search(
        r"(?:Accepted|Failed) \S+ for "
        r"(?:invalid user )?(\S+) from ",
        message,
        re.IGNORECASE
    )

    # Extract PAM session username
    pam_match = re.search(
        r"for user ([^\s(]+)",
        message
    )

    # Extract PAM authentication username
    user_match = re.search(
        r"\buser=([^\s;]+)",
        message
    )

    if ssh_match:
        username = ssh_match.group(1)

    elif pam_match:
        username = pam_match.group(1)

    elif user_match:
        username = user_match.group(1)

    # Build the OCSF Authentication event
    ocsf_event = {
        "class_uid": 3002,
        "category_uid": 3,
        "activity_id": activity_id,
        "type_uid": 300200 + activity_id,
        "severity_id": 1,
        "severity": "Informational",
        "status_id": status_id,
        "time": time_ms,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Syslog"
            }
        },
        "user": {
            "name": username or "Unknown"
        },
        "dst_endpoint": {
            "hostname": event["hostname"]
        },
        "service": {
            "name": event["application"]
        },
        "message": message,
        "raw_data": event["raw_data"]
    }

    # Extract remote SSH endpoint
    endpoint_match = re.search(
        r"\bfrom (\S+) port (\d+)",
        message
    )

    if endpoint_match:
        ocsf_event["src_endpoint"] = {
            "ip": endpoint_match.group(1),
            "port": int(endpoint_match.group(2))
        }

        ocsf_event["is_remote"] = True

    return ocsf_event
