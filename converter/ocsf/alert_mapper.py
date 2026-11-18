
from datetime import datetime


def map_suricata_alert(event):
    alert = event["alert"]

    timestamp = datetime.strptime(
        event["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z"
    )
    time_ms = int(timestamp.timestamp() * 1000)

    # Suricata priority: 1 = high, 2 = medium, 3 = low
    # OCSF severity: 2 = low, 3 = medium, 4 = high
    severity_map = {
        1: (4, "High"),
        2: (3, "Medium"),
        3: (2, "Low")
    }

    severity_id, severity = severity_map.get(
        alert.get("severity"), (1, "Informational")
    )

    ocsf_event = {
        "class_uid": 2004,
        "category_uid": 2,
        "activity_id": 1,
        "type_uid": 200401,
        "time": time_ms,
        "severity_id": severity_id,
        "severity": severity,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Suricata",
                "vendor_name": "OISF"
            },
            "original_event_uid": str(event.get("flow_id", ""))
        },
        "finding_info": {
            "uid": str(alert["signature_id"]),
            "title": alert.get("signature", "Suricata Alert"),
            "desc": alert.get("category", "")
        },
        "src_endpoint": {
            "ip": event.get("src_ip")
        },
        "dst_endpoint": {
            "ip": event.get("dest_ip")
        }
    }

    if "src_port" in event:
        ocsf_event["src_endpoint"]["port"] = event["src_port"]

    if "dest_port" in event:
        ocsf_event["dst_endpoint"]["port"] = event["dest_port"]

    return ocsf_event
