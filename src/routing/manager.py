from routing.rules import RoutingRule


class RoutingManager:
    """Manage rules-based event routing for SecBridge."""

    def __init__(self, config, supported_outputs):
        """Initialize routing configuration and rules."""

        if not isinstance(config, dict):
            raise ValueError(
                "Routing configuration must be a dictionary."
            )

        self.enabled = config.get("enabled", False)
        self.rules = []
        self.default_outputs = []
        self.default_store = True

        # Validate routing enabled setting
        if not isinstance(self.enabled, bool):
            raise ValueError(
                "Routing enabled must be true or false."
            )

        # Preserve existing behavior when routing is disabled
        if not self.enabled:
            return

        # Load routing rules
        rules = config.get("rules", [])

        if not isinstance(rules, list):
            raise ValueError(
                "Routing rules must be a list."
            )

        # Initialize and validate individual rules
        for rule_config in rules:
            rule = RoutingRule(
                rule_config,
                supported_outputs
            )

            self.rules.append(rule)

        # Load default routing configuration
        default_config = config.get("default", {})

        if not isinstance(default_config, dict):
            raise ValueError(
                "Default routing configuration must be a dictionary."
            )

        # Reuse RoutingRule validation for default destinations
        default_rule = RoutingRule(
            {
                "name": "Default",
                "outputs": default_config.get("outputs", []),
                "store": default_config.get("store", True)
            },
            supported_outputs
        )

        self.default_outputs = default_rule.outputs
        self.default_store = default_rule.store

    def route(self, source, event):
        """Determine output destinations and local storage."""

        # Forward to all enabled outputs when routing is disabled
        if not self.enabled:
            return None, True

        destinations = []
        store = False
        matched = False

        # Evaluate all configured routing rules
        for rule in self.rules:

            if rule.matches(source, event):
                matched = True

                # Combine destinations without duplicates
                for destination in rule.outputs:
                    if destination not in destinations:
                        destinations.append(destination)

                # Store locally if any matching rule requests it
                if rule.store:
                    store = True

        # Apply default routing when no rules match
        if not matched:
            return self.default_outputs.copy(), self.default_store

        return destinations, store
