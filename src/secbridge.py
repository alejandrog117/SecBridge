import json

from config_loader import load_config, resolve_path
from inputs.suricata import read_suricata
from ocsf.mappers.suricata.flow import map_suricata_flow
from ocsf.mappers.suricata.alert import map_suricata_alert
from ocsf.mappers.suricata.dns import map_suricata_dns
from ocsf.validator import validate_ocsf_event, check_ocsf_dependencies
from outputs.splunk import send_to_splunk


def main():
    print("SecBridge: Starting connector...")

    config = load_config()

    # Verify official OCSF dependencies
    try:
        check_ocsf_dependencies()
        print("SecBridge: Official OCSF 1.7.0 validation enabled.")

    except FileNotFoundError as error:
        print(f"SecBridge: {error}")
        print("SecBridge: Run ./scripts/setup_ocsf.sh first.")
        return

    # Suricata input configuration
    suricata_config = config["inputs"]["suricata"]

    if not suricata_config["enabled"]:
        print("SecBridge: Suricata input is disabled.")
        return

    # Local storage configuration
    storage_config = config["storage"]
    output_file = None

    if storage_config["enabled"]:
        try:
            output_file = resolve_path(storage_config["path"])
            output_file.parent.mkdir(parents=True, exist_ok=True)
            print(f"SecBridge: Local storage enabled: {output_file}")

        except Exception as error:
            output_file = None
            print(f"SecBridge: Storage setup error: {error}")

    else:
        print("SecBridge: Local storage disabled.")

    # Splunk output configuration
    splunk_config = config["outputs"]["splunk"]

    if splunk_config["enabled"]:
        print("SecBridge: Splunk forwarding enabled.")
    else:
        print("SecBridge: Splunk forwarding disabled.")

    # Warn if no destinations are enabled
    if not storage_config["enabled"] and not splunk_config["enabled"]:
        print("SecBridge: Warning - No destinations enabled.")

    # Start reading Suricata events
    for event in read_suricata(suricata_config["path"]):

        # Normalize Suricata events into OCSF
        try:
            event_type = event.get("event_type")

            if event_type == "flow":
                ocsf_event = map_suricata_flow(event)

            elif event_type == "alert":
                ocsf_event = map_suricata_alert(event)

            elif event_type == "dns":
                ocsf_event = map_suricata_dns(event)

            else:
                continue

        except Exception as error:
            print(f"SecBridge: Normalization error: {error}")
            continue

        # Validate against the official OCSF schema
        if not validate_ocsf_event(ocsf_event):
            print("SecBridge: Invalid OCSF event rejected.")
            continue

        print("SecBridge: Official OCSF validation passed.")

        # Save validated OCSF events locally
        if storage_config["enabled"] and output_file is not None:
            try:
                with open(output_file, "a", encoding="utf-8") as file:
                    file.write(json.dumps(ocsf_event) + "\n")

                print("SecBridge: Event saved locally.")

            except Exception as error:
                print(f"SecBridge: Storage error: {error}")

        # Forward validated OCSF events to Splunk
        if splunk_config["enabled"]:
            try:
                send_to_splunk(ocsf_event, splunk_config)

            except Exception as error:
                print(f"SecBridge: Splunk forwarding error: {error}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSecBridge: Shutting down gracefully...")
