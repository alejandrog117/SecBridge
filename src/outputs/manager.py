from outputs.splunk import send_to_splunk
from outputs.wazuh import send_to_wazuh
from outputs.graylog import send_to_graylog


# Registry of supported output handlers
OUTPUT_HANDLERS = {
    "splunk": send_to_splunk,
    "wazuh": send_to_wazuh,
    "graylog": send_to_graylog

}


class OutputManager:
    """Manage SecBridge output destinations."""

    def __init__(self, config):
        self.config = config
        self.outputs = {}

    def start(self):
        """Initialize all enabled and supported outputs."""

        for destination, settings in self.config.items():

            if not isinstance(settings, dict):
                print(
                    f"SecBridge: Invalid configuration "
                    f"for {destination}"
                )
                continue

            if not settings.get("enabled", False):
                continue

            handler = OUTPUT_HANDLERS.get(destination)

            if handler is None:
                print(
                    f"SecBridge: Unsupported output: "
                    f"{destination}"
                )
                continue

            self.outputs[destination] = (
                handler,
                settings
            )

            print(
                f"SecBridge: {destination.capitalize()} "
                "forwarding enabled."
            )

        return len(self.outputs)


    def send(self, event, destinations=None):
        """Forward an event to selected enabled outputs."""

        for destination, (handler, settings) in self.outputs.items():

            # Skip outputs not selected by the routing manager
            if (
                destinations is not None
                and destination not in destinations
            ):
                continue

            try:
                handler(event, settings)

            except Exception as error:
                print(
                    f"SecBridge: {destination.capitalize()} "
                    f"forwarding error: {error}"
                )
