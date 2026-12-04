import json
import os

from config_loader import resolve_path


def send_to_wazuh(ocsf_event, config):
    """Write an OCSF event for the Wazuh agent."""

    path = resolve_path(
        config.get("path", "data/wazuh_events.jsonl")
    )

    # Create the output directory if necessary
    path.parent.mkdir(parents=True, exist_ok=True)

    # Create the file with restricted permissions
    fd = os.open(
        path,
        os.O_CREAT | os.O_APPEND | os.O_WRONLY,
        0o600
    )

    with os.fdopen(fd, "a", encoding="utf-8") as file:
        os.fchmod(file.fileno(), 0o600)
        file.write(json.dumps(ocsf_event) + "\n")

    print("SecBridge: Event written for Wazuh.")
