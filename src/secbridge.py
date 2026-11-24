
import json

from config_loader import load_config, resolve_path
from inputs.suricata import read_suricata
from ocsf.mapper import map_suricata_flow
from ocsf.alert_mapper import map_suricata_alert
from ocsf.dns_mapper import map_suricata_dns
from outputs.splunk import send_to_splunk


def main():
    print("SecBridge: Starting connector...")

    config = load_config()

    # Suricata input configuration
    suricata_config = config["inputs"]["suricata"]

    if not suricata_config["enabled"]:
        print("SecBridge: Suricata input is disabled.")
        return

    # Local storage configuration
    storage_config = config["storage"]

    if storage_config["enabled"]:
        output_file = resolve_path(storage_config["path"])
        output_file.parent.mkdir(parents=True, exist_ok=True)

    # Splunk output configuration
    splunk_config = config["outputs"]["splunk"]

    # Start reading Suricata events
    for event in read_suricata(suricata_config["path"]):
        try:
            event_type = event.get("event_type")

            # Convert Suricata events to OCSF
            if event_type == "flow":
                ocsf_event = map_suricata_flow(event)

            elif event_type == "alert":
                ocsf_event = map_suricata_alert(event)

            elif event_type == "dns":
                ocsf_event = map_suricata_dns(event)

            else:
                continue

            # Save normalized events locally
            if storage_config["enabled"]:
                with open(output_file, "a", encoding="utf-8") as file:
                    file.write(json.dumps(ocsf_event) + "\n")

            # Forward events to Splunk
            if splunk_config["enabled"]:
                send_to_splunk(ocsf_event, splunk_config)

            print("SecBridge: Event processed successfully")

        except Exception as error:
            print(f"SecBridge error: {error}")


if __name__ == "__main__":
    main()
