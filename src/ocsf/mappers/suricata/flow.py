
from datetime import datetime


def map_suricata_flow(event):
    # Convert Suricata timestamp to Unix milliseconds
    timestamp = datetime.strptime(
        event["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z"
    )
    time_ms = int(timestamp.timestamp() * 1000)

    # Build an OCSF Network Activity event
    ocsf_event = {
        "class_uid": 4001,
        "category_uid": 4,
        "activity_id": 6,
        "type_uid": 400106,
        "severity_id": 1,
        "severity": "Informational",
        "time": time_ms,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "SecBridge",
                "vendor_name": "SecBridge"
            },
            "original_event_uid": str(event.get("flow_id", ""))
        },
        "src_endpoint": {
            "ip": event.get("src_ip")
        },
        "dst_endpoint": {
            "ip": event.get("dest_ip")
        },
        "connection_info": {
            "direction_id": 0,
            "protocol_name": event.get("proto", "").lower()
        }
    }

    # Include ports only when Suricata provides them
    if "src_port" in event:
        ocsf_event["src_endpoint"]["port"] = event["src_port"]

    if "dest_port" in event:
        ocsf_event["dst_endpoint"]["port"] = event["dest_port"]

    return ocsf_event
