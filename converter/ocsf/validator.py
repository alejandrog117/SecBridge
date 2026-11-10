
def validate_ocsf_event(event):
    # Required fields for our initial Network Activity format
    required_fields = {
        "class_uid": int,
        "category_uid": int,
        "activity_id": int,
        "type_uid": int,
        "time": int,
        "severity_id": int,
        "metadata": dict,
        "src_endpoint": dict,
        "dst_endpoint": dict,
        "connection_info": dict
    }

    for field, expected_type in required_fields.items():
        if field not in event:
            print(f"Validation failed: Missing {field}")
            return False

        if type(event[field]) is not expected_type:
            print(f"Validation failed: Invalid type for {field}")
            return False

    # Verify Network Activity classification
    if event["class_uid"] != 4001:
        print("Validation failed: Incorrect class_uid")
        return False

    if event["category_uid"] != 4:
        print("Validation failed: Incorrect category_uid")
        return False

    if event["type_uid"] != event["class_uid"] * 100 + event["activity_id"]:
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
