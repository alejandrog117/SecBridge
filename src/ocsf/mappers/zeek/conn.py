def map_zeek_conn(event):
    """Convert a Zeek connection event into OCSF Network Activity."""

    # Convert Zeek Unix timestamp to milliseconds
    time_ms = int(event["ts"] * 1000)

    protocol = event.get("proto", "").lower()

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
                "name": "Zeek",
                "vendor_name": "Zeek"
            },
            "original_event_uid": str(event["uid"])
        },
        "src_endpoint": {
            "ip": event["id.orig_h"]
        },
        "dst_endpoint": {
            "ip": event["id.resp_h"]
        },
        "connection_info": {
            "direction_id": 0,
            "protocol_name": protocol
        }
    }

    # Include ports only for transport protocols
    if protocol in ("tcp", "udp", "sctp"):

        if "id.orig_p" in event:
            ocsf_event["src_endpoint"]["port"] = event["id.orig_p"]

        if "id.resp_p" in event:
            ocsf_event["dst_endpoint"]["port"] = event["id.resp_p"]

    return ocsf_event
