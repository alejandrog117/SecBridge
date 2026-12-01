import json

from config_loader import load_config, resolve_path
from inputs.manager import InputManager
from ocsf.mappers.registry import normalize_event
from ocsf.validator import validate_ocsf_event, check_ocsf_dependencies
from outputs.splunk import send_to_splunk


def main():
    print("SecBridge: Starting connector...")

    config = load_config()

    # Verify official OCSF dependencies
    try:
        check_ocsf_dependencies()

    except FileNotFoundError as error:
        print(f"SecBridge: {error}")
        print("SecBridge: Run ./scripts/setup_ocsf.sh first.")
        return

    # Local storage configuration
    storage_config = config["storage"]
    output_file = None

    if storage_config["enabled"]:
        try:
            output_file = resolve_path(storage_config["path"])
            output_file.parent.mkdir(parents=True, exist_ok=True)

            print("SecBridge: Local storage enabled.")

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

    # Warn if no destinations are available
    if output_file is None and not splunk_config["enabled"]:
        print("SecBridge: Warning - No destinations available.")

    # Initialize the input manager
    manager = InputManager(config["inputs"])

    try:
        active_inputs = manager.start()

        if active_inputs == 0:
            print("SecBridge: No supported inputs enabled.")
            return

        # Process events from all enabled inputs
        for source, event in manager.read_events():

            event_type = event.get("event_type")

            # Normalize events into OCSF
            try:
                ocsf_event = normalize_event(source, event)

            except Exception as error:
                print(
                    f"SecBridge: {source}/{event_type} "
                    f"normalization error: {error}"
                )
                continue

            # Validate against the official OCSF schema
            if not validate_ocsf_event(ocsf_event):
                print(
                    f"SecBridge: {source}/{event_type} "
                    "failed OCSF validation."
                )
                continue

            # Save validated events locally
            if output_file is not None:
                try:
                    with open(
                        output_file, "a", encoding="utf-8"
                    ) as file:
                        file.write(json.dumps(ocsf_event) + "\n")

                    print("SecBridge: Event saved locally.")

                except Exception as error:
                    print(f"SecBridge: Storage error: {error}")

            # Forward validated events to Splunk
            if splunk_config["enabled"]:
                try:
                    send_to_splunk(ocsf_event, splunk_config)

                except Exception as error:
                    print(f"SecBridge: Splunk forwarding error: {error}")

    except KeyboardInterrupt:
        print("\nSecBridge: Shutting down...")

    finally:
        manager.stop()


if __name__ == "__main__":
    main()
