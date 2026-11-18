from ocsf.dns_mapper import map_suricata_dns
from ocsf.alert_mapper import map_suricata_alert
from inputs.suricata import read_suricata
from ocsf.mapper import map_suricata_flow
from outputs.splunk import send_to_splunk
import json

OUTPUT_FILE = "../data/ocsf_events.jsonl"

def main():
    print("SecBridge: Starting connector...")

    for event in read_suricata():
        try:
            # Convert Suricata event to OCSF
            event_type = event.get("event_type")

            if event_type == "flow":
                ocsf_event =map_suricata_flow(event)

            elif event_type == "alert":
                ocsf_event = map_suricata_alert(event)

            elif event_type == "dns":
                ocsf_event = map_suricata_dns(event)

            else:
                continue

            # Save the normalized event locally
            with open(OUTPUT_FILE, "a") as file:
                file.write(json.dumps(ocsf_event) + "\n")

            # Forward the event to Splunk
            send_to_splunk(ocsf_event)

            print("SecBridge: Event processed successfully")

        except Exception as error:
            print(f"SecBridge error: {error}")

if __name__ == "__main__":
    main()

