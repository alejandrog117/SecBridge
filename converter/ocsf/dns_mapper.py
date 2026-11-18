
from datetime import datetime


def map_suricata_dns(event):
    # Convert Suricata timestamp to milliseconds
    timestamp = datetime.strptime(
        event["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z"
    )
    time_ms = int(timestamp.timestamp() * 1000)

    dns = event.get("dns", {})
    queries = dns.get("queries", [])
    query = queries[0] if queries else {}

    # Determine DNS activity
    dns_type = dns.get("type", "")
    if dns_type == "request":
        activity_id = 1
    elif dns_type == "response":
        activity_id = 2
    else:
        activity_id = 0

    ocsf_event = {
        "class_uid": 4003,
        "category_uid": 4,
        "activity_id": activity_id,
        "type_uid": 400300 + activity_id,
        "severity_id": 1,
        "severity": "Informational",
        "time": time_ms,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Suricata",
                "vendor_name": "OISF"
            },
            "original_event_uid": str(event.get("flow_id", ""))
        },
        "src_endpoint": {
            "ip": event.get("src_ip")
        },
        "dst_endpoint": {
            "ip": event.get("dest_ip")
        },
        "query": {
            "hostname": query.get("rrname"),
            "type": query.get("rrtype")
        }
    }

    if "src_port" in event:
        ocsf_event["src_endpoint"]["port"] = event["src_port"]

    if "dest_port" in event:
        ocsf_event["dst_endpoint"]["port"] = event["dest_port"]

    return ocsf_event
