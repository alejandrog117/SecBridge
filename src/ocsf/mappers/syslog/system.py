from datetime import datetime


def map_syslog_system(event):
    """Convert general Syslog messages into OCSF Base Events."""

    time_ms = int(
        datetime.fromisoformat(event["timestamp"]).timestamp() * 1000
    )

    ocsf_event = {
        "class_uid": 0,
        "category_uid": 0,
        "activity_id": 0,
        "type_uid": 0,
        "severity_id": 0,
        "severity": "Unknown",
        "time": time_ms,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Syslog"
            }
        },
        "message": event["message"],
        "raw_data": event["raw_data"],
        "unmapped": {
            "hostname": event["hostname"],
            "application": event["application"]
        }
    }

    if event["pid"] is not None:
        ocsf_event["unmapped"]["pid"] = event["pid"]

    return ocsf_event
