import re

from routing.filters import matches_filters


class RoutingRule:
    """Represent an individual SecBridge routing rule."""

    def __init__(self, config, supported_outputs):
        """Initialize and validate a routing rule."""

        if not isinstance(config, dict):
            raise ValueError(
                "Routing rule must be a dictionary."
            )

        self.name = config.get("name")
        self.filters = config.get("filters", {})
        self.outputs = config.get("outputs", [])
        self.store = config.get("store", False)

        # Validate rule name
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError(
                "Routing rule requires a valid name."
            )

        # Validate filter configuration
        if not isinstance(self.filters, dict):
            raise ValueError(
                f"Rule '{self.name}' filters must be a dictionary."
            )

        # Avoid modifying the original configuration
        self.filters = self.filters.copy()

        # Validate supported filter names
        supported_filters = {
            "source",
            "event_type",
            "regex"
        }

        for key in self.filters:
            if key not in supported_filters:
                raise ValueError(
                    f"Rule '{self.name}' has unsupported filter: {key}"
                )

        # Validate source and event type filters
        for key in ("source", "event_type"):
            if key in self.filters:
                value = self.filters[key]

                if not isinstance(value, str) or not value.strip():
                    raise ValueError(
                        f"Rule '{self.name}' has invalid {key}."
                    )

        # Validate and compile regular expressions
        if "regex" in self.filters:
            pattern = self.filters["regex"]

            if not isinstance(pattern, str) or not pattern.strip():
                raise ValueError(
                    f"Rule '{self.name}' has invalid regex."
                )

            try:
                self.filters["regex"] = re.compile(pattern)

            except re.error as error:
                raise ValueError(
                    f"Rule '{self.name}' has invalid regex: {error}"
                ) from error

        # Validate output destinations
        if not isinstance(self.outputs, list):
            raise ValueError(
                f"Rule '{self.name}' outputs must be a list."
            )

        for destination in self.outputs:
            if (
                not isinstance(destination, str)
                or destination not in supported_outputs
            ):
                raise ValueError(
                    f"Rule '{self.name}' has unsupported output: "
                    f"{destination}"
                )

        # Remove duplicate destinations while preserving order
        self.outputs = list(dict.fromkeys(self.outputs))

        # Validate local storage setting
        if not isinstance(self.store, bool):
            raise ValueError(
                f"Rule '{self.name}' store must be true or false."
            )

    def matches(self, source, event):
        """Determine whether an event matches this rule."""

        return matches_filters(
            source,
            event,
            self.filters
        )
