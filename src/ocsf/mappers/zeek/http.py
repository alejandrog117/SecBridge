# OCSF HTTP Activity IDs
HTTP_ACTIVITY_IDS = {
    "CONNECT": 1,
    "DELETE": 2,
    "GET": 3,
    "HEAD": 4,
    "OPTIONS": 5,
    "POST": 6,
    "PUT": 7,
    "TRACE": 8,
    "PATCH": 9
}


def map_zeek_http(event):
    """Convert a Zeek HTTP event into OCSF HTTP Activity."""

    # Convert Zeek Unix timestamp to milliseconds
    time_ms = int(event["ts"] * 1000)

    # Determine HTTP activity
    method = event.get("method", "").upper()
    activity_id = HTTP_ACTIVITY_IDS.get(method, 99 if method else 0)

    # Build an OCSF HTTP Activity event
    ocsf_event = {
        "class_uid": 4002,
        "category_uid": 4,
        "activity_id": activity_id,
        "type_uid": 400200 + activity_id,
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
        }
    }

    if activity_id == 99:
        ocsf_event["activity_name"] = method

    # Include endpoint ports when available
    if "id.orig_p" in event:
        ocsf_event["src_endpoint"]["port"] = event["id.orig_p"]

    if "id.resp_p" in event:
        ocsf_event["dst_endpoint"]["port"] = event["id.resp_p"]

    # Build HTTP request object
    http_request = {}

    if method:
        http_request["http_method"] = method

    if "version" in event:
        http_request["version"] = event["version"]

    if "request_body_len" in event:
        http_request["body_length"] = event["request_body_len"]

    if http_request:
        ocsf_event["http_request"] = http_request

    # Build HTTP response object
    if "status_code" in event:
        http_response = {
            "code": event["status_code"]
        }

        if "status_msg" in event:
            http_response["status"] = event["status_msg"]

        if "response_body_len" in event:
            http_response["body_length"] = event["response_body_len"]

        ocsf_event["http_response"] = http_response

    # Enforce HTTP Activity object constraint
    if not http_request and "http_response" not in ocsf_event:
        raise ValueError("Zeek event contains no HTTP request or response information")

    return ocsf_event
