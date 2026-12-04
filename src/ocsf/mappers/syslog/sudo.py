import re
from datetime import datetime


def map_syslog_sudo(event):
    """Convert sudo command records into OCSF Base Events."""

    time_ms = int(
        datetime.fromisoformat(event["timestamp"]).timestamp() * 1000
    )

    message = event["message"]

    # Extract the requesting user
    user_match = re.match(r"^\s*(\S+)\s*:", message)

    # Extract sudo command attributes
    fields = {}

    for key in ("TTY", "PWD", "USER"):
        match = re.search(
            rf"\b{key}=([^;]+)",
            message
        )

        if match:
            fields[key] = match.group(1).strip()

    # Preserve the complete command and arguments
    command_match = re.search(r"\bCOMMAND=(.*)$", message)

    ocsf_event = {
        "class_uid": 0,
        "category_uid": 0,
        "activity_id": 99,
        "activity_name": "Sudo Command",
        "type_uid": 99,
        "type_name": "Base Event: Sudo Command",
        "severity_id": 0,
        "severity": "Unknown",
        "status_id": 0,
        "time": time_ms,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Syslog"
            }
        },
        "message": message,
        "raw_data": event["raw_data"],
        "unmapped": {
            "hostname": event["hostname"],
            "application": event["application"],
            "event_type": "sudo"
        }
    }

    details = ocsf_event["unmapped"]

    if user_match:
        details["requesting_user"] = user_match.group(1)

    if "TTY" in fields:
        details["terminal"] = fields["TTY"]

    if "PWD" in fields:
        details["working_directory"] = fields["PWD"]

    if "USER" in fields:
        details["target_user"] = fields["USER"]

    if command_match:
        details["command"] = command_match.group(1)

    if event["pid"] is not None:
        details["pid"] = event["pid"]

    return ocsf_event
