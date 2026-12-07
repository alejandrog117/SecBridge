def map_zeek_dns(event):
    """Convert a Zeek DNS event into OCSF DNS Activity."""

    # Convert Zeek Unix timestamp to milliseconds
    time_ms = int(event["ts"] * 1000)

    # Determine DNS activity
    if "rcode" in event or "answers" in event:
        activity_id = 2
    elif event.get("query"):
        activity_id = 1
    else:
        activity_id = 0

    # Build an OCSF DNS Activity event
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
    }

    # Include DNS query information when available
    if event.get("query"):
        ocsf_event["query"] = {
            "hostname": event["query"]
        }

        if event.get("qtype_name"):
            ocsf_event["query"]["type"] = event["qtype_name"]

    # Include endpoint ports when available
    if "id.orig_p" in event:
        ocsf_event["src_endpoint"]["port"] = event["id.orig_p"]

    if "id.resp_p" in event:
        ocsf_event["dst_endpoint"]["port"] = event["id.resp_p"]

    return ocsf_event

