import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from routing.manager import RoutingManager


SUPPORTED_OUTPUTS = {
    "splunk",
    "wazuh",
    "graylog"
}


# Configuration validation tests

@pytest.mark.parametrize(
    "config",
    [None, [], "invalid", 123, True]
)
def test_invalid_routing_configuration(config):
    with pytest.raises(ValueError, match="dictionary"):
        RoutingManager(config, SUPPORTED_OUTPUTS)


@pytest.mark.parametrize(
    "enabled",
    ["true", "false", 1, 0, None]
)
def test_invalid_enabled_setting(enabled):
    with pytest.raises(ValueError, match="true or false"):
        RoutingManager(
            {"enabled": enabled},
            SUPPORTED_OUTPUTS
        )


@pytest.mark.parametrize(
    "rules",
    [None, {}, "invalid", 123]
)
def test_invalid_rules_configuration(rules):
    with pytest.raises(ValueError, match="must be a list"):
        RoutingManager(
            {
                "enabled": True,
                "rules": rules
            },
            SUPPORTED_OUTPUTS
        )


@pytest.mark.parametrize(
    "default",
    [None, [], "invalid", 123]
)
def test_invalid_default_configuration(default):
    with pytest.raises(ValueError, match="dictionary"):
        RoutingManager(
            {
                "enabled": True,
                "default": default
            },
            SUPPORTED_OUTPUTS
        )


def test_invalid_default_output():
    with pytest.raises(ValueError, match="unsupported output"):
        RoutingManager(
            {
                "enabled": True,
                "default": {
                    "outputs": ["unknown"]
                }
            },
            SUPPORTED_OUTPUTS
        )


def test_invalid_default_storage():
    with pytest.raises(ValueError, match="store must be"):
        RoutingManager(
            {
                "enabled": True,
                "default": {
                    "store": "yes"
                }
            },
            SUPPORTED_OUTPUTS
        )


# Backward compatibility tests

def test_routing_disabled():
    manager = RoutingManager(
        {"enabled": False},
        SUPPORTED_OUTPUTS
    )

    destinations, store = manager.route(
        "suricata",
        {"event_type": "alert"}
    )

    assert destinations is None
    assert store is True


def test_missing_routing_configuration():
    manager = RoutingManager({}, SUPPORTED_OUTPUTS)

    assert manager.enabled is False
    assert manager.route("zeek", {}) == (None, True)


# Default routing tests

def test_enabled_without_rules():
    manager = RoutingManager(
        {"enabled": True},
        SUPPORTED_OUTPUTS
    )

    assert manager.rules == []
    assert manager.route("suricata", {}) == ([], True)


def test_default_routing():
    manager = RoutingManager(
        {
            "enabled": True,
            "default": {
                "outputs": ["graylog"],
                "store": False
            }
        },
        SUPPORTED_OUTPUTS
    )

    assert manager.route("syslog", {}) == (
        ["graylog"],
        False
    )


def test_unmatched_event_uses_default():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Suricata Alerts",
                    "filters": {
                        "source": "suricata",
                        "event_type": "alert"
                    },
                    "outputs": ["splunk"]
                }
            ],
            "default": {
                "outputs": ["graylog"],
                "store": True
            }
        },
        SUPPORTED_OUTPUTS
    )

    event = {"event_type": "dns"}

    assert manager.route("zeek", event) == (
        ["graylog"],
        True
    )


# Single destination routing

def test_single_destination():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Suricata Alerts",
                    "filters": {
                        "source": "suricata",
                        "event_type": "alert"
                    },
                    "outputs": ["splunk"],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    event = {"event_type": "alert"}

    assert manager.route("suricata", event) == (
        ["splunk"],
        True
    )


# Multiple destination routing

def test_multiple_destinations():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "All SIEMs",
                    "filters": {"source": "suricata"},
                    "outputs": [
                        "splunk",
                        "wazuh",
                        "graylog"
                    ],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    destinations, store = manager.route(
        "suricata",
        {"event_type": "alert"}
    )

    assert destinations == ["splunk", "wazuh", "graylog"]
    assert store is True


# Multiple matching rules

def test_combined_matching_rules():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Zeek Events",
                    "filters": {"source": "zeek"},
                    "outputs": ["splunk"],
                    "store": False
                },
                {
                    "name": "DNS Events",
                    "filters": {"event_type": "dns"},
                    "outputs": ["graylog"],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    event = {"event_type": "dns"}

    assert manager.route("zeek", event) == (
        ["splunk", "graylog"],
        True
    )


def test_duplicate_destination_prevention():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Rule One",
                    "filters": {"source": "suricata"},
                    "outputs": ["splunk", "wazuh"]
                },
                {
                    "name": "Rule Two",
                    "filters": {"event_type": "alert"},
                    "outputs": ["splunk", "graylog"]
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    destinations, store = manager.route(
        "suricata",
        {"event_type": "alert"}
    )

    assert destinations == ["splunk", "wazuh", "graylog"]
    assert destinations.count("splunk") == 1
    assert store is False


# Conditional local storage

def test_storage_only():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Local Storage Only",
                    "filters": {"event_type": "flow"},
                    "outputs": [],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    assert manager.route(
        "suricata",
        {"event_type": "flow"}
    ) == ([], True)


def test_forward_without_storage():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Forward Only",
                    "filters": {"source": "zeek"},
                    "outputs": ["splunk"],
                    "store": False
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    assert manager.route("zeek", {}) == (
        ["splunk"],
        False
    )


def test_discard_event():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Discard Flow Events",
                    "filters": {"event_type": "flow"},
                    "outputs": [],
                    "store": False
                }
            ],
            "default": {
                "outputs": ["splunk"],
                "store": True
            }
        },
        SUPPORTED_OUTPUTS
    )

    assert manager.route(
        "suricata",
        {"event_type": "flow"}
    ) == ([], False)


# Regex-based routing

def test_regex_routing():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Authentication Failures",
                    "filters": {
                        "source": "syslog",
                        "regex": r"Failed\s+password"
                    },
                    "outputs": ["splunk", "wazuh"],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    event = {"message": "Failed password for admin"}

    assert manager.route("syslog", event) == (
        ["splunk", "wazuh"],
        True
    )


def test_regex_no_match():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Authentication Failures",
                    "filters": {"regex": "Failed password"},
                    "outputs": ["splunk"]
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    event = {"message": "Accepted password for admin"}

    assert manager.route("syslog", event) == ([], True)


# Routing state isolation

def test_default_outputs_are_independent():
    manager = RoutingManager(
        {
            "enabled": True,
            "default": {
                "outputs": ["splunk"],
                "store": True
            }
        },
        SUPPORTED_OUTPUTS
    )

    destinations, _ = manager.route("zeek", {})
    destinations.append("graylog")

    assert manager.route("zeek", {}) == (
        ["splunk"],
        True
    )


def test_events_are_routed_independently():
    manager = RoutingManager(
        {
            "enabled": True,
            "rules": [
                {
                    "name": "Suricata Events",
                    "filters": {"source": "suricata"},
                    "outputs": ["splunk"],
                    "store": False
                },
                {
                    "name": "Zeek Events",
                    "filters": {"source": "zeek"},
                    "outputs": ["graylog"],
                    "store": True
                }
            ]
        },
        SUPPORTED_OUTPUTS
    )

    assert manager.route("suricata", {}) == (
        ["splunk"],
        False
    )

    assert manager.route("zeek", {}) == (
        ["graylog"],
        True
    )

    assert manager.route("syslog", {}) == ([], True)
