import argparse
import json
import os

from config_loader import load_config, resolve_path
from inputs.manager import InputManager
from ocsf.mappers.registry import normalize_event
from ocsf.validator import validate_ocsf_event, check_ocsf_dependencies
from outputs.manager import OutputManager, OUTPUT_HANDLERS
from routing.manager import RoutingManager


def main(config_path=None):
    print("SecBridge: Starting connector...")

    if config_path is None:
        config = load_config()
    else:
        config = load_config(config_path)

    # Verify official OCSF dependencies
    try:
        check_ocsf_dependencies()

    except FileNotFoundError as error:
        print(f"SecBridge: {error}")
        print("SecBridge: Run ./scripts/setup_ocsf.sh first.")
        return

    # Initialize the routing manager
    routing_manager = RoutingManager(
        config.get("routing", {}),
        OUTPUT_HANDLERS
    )

    if routing_manager.enabled:
        print(
            f"SecBridge: Rules-based routing enabled "
            f"({len(routing_manager.rules)} rules loaded)."
        )
    else:
        print("SecBridge: Rules-based routing disabled.")

    # Local storage configuration
    storage_config = config["storage"]
    output_file = None

    if storage_config["enabled"]:
        try:
            output_file = resolve_path(storage_config["path"])
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # Create the storage file with restricted permissions
            fd = os.open(
                output_file,
                os.O_CREAT | os.O_APPEND | os.O_WRONLY,
                0o600
            )
            os.close(fd)

            # Restrict permissions on existing storage files
            output_file.chmod(0o600)

            print("SecBridge: Local storage enabled.")

        except Exception as error:
            output_file = None
            print(f"SecBridge: Storage setup error: {error}")

    else:
        print("SecBridge: Local storage disabled.")

    # Initialize the output manager
    output_manager = OutputManager(config["outputs"])
    active_outputs = output_manager.start()

    # Warn if no destinations are available
    if output_file is None and active_outputs == 0:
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

            # Evaluate routing rules using the original event
            destinations, store = routing_manager.route(
                source,
                event
            )

            # Save validated events when permitted by routing
            if output_file is not None and store:
                try:
                    with open(
                        output_file, "a", encoding="utf-8"
                    ) as file:
                        file.write(json.dumps(ocsf_event) + "\n")

                    print("SecBridge: Event saved locally.")

                except Exception as error:
                    print(f"SecBridge: Storage error: {error}")

            # Forward validated events to selected outputs
            if destinations is None:
                output_manager.send(ocsf_event)
            else:
                output_manager.send(ocsf_event, destinations)

    except KeyboardInterrupt:
        print("\nSecBridge: Shutting down...")

    finally:
        manager.stop()


def cli():
    parser = argparse.ArgumentParser(
        description="SecBridge Security Log Connector"
    )

    parser.add_argument(
        "--config",
        help="Path to a custom YAML configuration file",
        default=None
    )

    args = parser.parse_args()
    main(args.config)


if __name__ == "__main__":
    cli()
