
def validate_ocsf_event(event):
    # Fields required by both supported event types
    required_fields = {
        "class_uid": int,
        "category_uid": int,
        "activity_id": int,
        "type_uid": int,
        "time": int,
        "severity_id": int,
        "metadata": dict
    }

    for field, expected_type in required_fields.items():
        if type(event.get(field)) is not expected_type:
            print(f"Validation failed: Missing or invalid {field}")
            return False

    class_uid = event["class_uid"]

    # Validate supported event classifications
    if class_uid == 4001:
        if event["category_uid"] != 4:
            print("Validation failed: Invalid Network Activity category")
            return False

        additional_fields = {
            "src_endpoint": dict,
            "dst_endpoint": dict,
            "connection_info": dict
        }

    elif class_uid == 2004:
        if event["category_uid"] != 2:
            print("Validation failed: Invalid Detection Finding category")
            return False

        additional_fields = {
            "finding_info": dict
        }

    elif class_uid == 4003:
        if event["category_uid"] != 4:
            print("Validation failed: Invalid DNS Activity category")
            return False

        additional_fields = {
            "src_endpoint": dict,
            "dst_endpoint": dict,
            "query": dict
        }

    else:
        print("Validation failed: Unsupported OCSF class")
        return False

    for field, expected_type in additional_fields.items():
        if type(event.get(field)) is not expected_type:
            print(f"Validation failed: Missing or invalid {field}")
            return False

    # Verify type_uid
    expected_type_uid = class_uid * 100 + event["activity_id"]

    if event["type_uid"] != expected_type_uid:
        print("Validation failed: Incorrect type_uid")
        return False

    # Verify metadata
    metadata = event["metadata"]

    if not isinstance(metadata.get("version"), str):
        print("Validation failed: Missing metadata version")
        return False

    if not isinstance(metadata.get("product"), dict):
        print("Validation failed: Missing metadata product")
        return False

    print("SecBridge: Basic validation passed!")
    return True

