import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from routing.rules import RoutingRule


SUPPORTED_OUTPUTS = {
    "splunk",
    "wazuh",
    "graylog"
}


# Valid routing rule tests

def test_valid_rule():
    config = {
        "name": "Suricata Alerts",
        "filters": {
            "source": "suricata",
            "event_type": "alert"
        },
        "outputs": ["splunk", "wazuh"],
        "store": True
    }

    rule = RoutingRule(config, SUPPORTED_OUTPUTS)

    assert rule.name == "Suricata Alerts"
    assert rule.filters["source"] == "suricata"
    assert rule.filters["event_type"] == "alert"
    assert rule.outputs == ["splunk", "wazuh"]
    assert rule.store is True


def test_rule_default_values():
    rule = RoutingRule(
        {"name": "Default Rule"},
        SUPPORTED_OUTPUTS
    )

    assert rule.filters == {}
    assert rule.outputs == []
    assert rule.store is False


def test_rule_multiple_outputs():
    rule = RoutingRule(
        {
            "name": "Multiple Outputs",
            "outputs": ["splunk", "wazuh", "graylog"]
        },
        SUPPORTED_OUTPUTS
    )

    assert rule.outputs == ["splunk", "wazuh", "graylog"]


def test_rule_duplicate_outputs():
    rule = RoutingRule(
        {
            "name": "Duplicate Outputs",
            "outputs": [
                "splunk",
                "wazuh",
                "splunk",
                "graylog",
                "wazuh"
            ]
        },
        SUPPORTED_OUTPUTS
    )

    assert rule.outputs == ["splunk", "wazuh", "graylog"]


def test_rule_storage_only():
    rule = RoutingRule(
        {
            "name": "Storage Only",
            "outputs": [],
            "store": True
        },
        SUPPORTED_OUTPUTS
    )

    assert rule.outputs == []
    assert rule.store is True


# Invalid configuration tests

@pytest.mark.parametrize(
    "config",
    [None, [], "invalid", 123, True]
)
def test_invalid_rule_configuration(config):
    with pytest.raises(ValueError, match="dictionary"):
        RoutingRule(config, SUPPORTED_OUTPUTS)


def test_missing_rule_name():
    with pytest.raises(ValueError, match="valid name"):
        RoutingRule({}, SUPPORTED_OUTPUTS)


@pytest.mark.parametrize(
    "name",
    ["", "   ", None, 123, False]
)
def test_invalid_rule_name(name):
    with pytest.raises(ValueError, match="valid name"):
        RoutingRule(
            {"name": name},
            SUPPORTED_OUTPUTS
        )


# Filter validation tests

@pytest.mark.parametrize(
    "filters",
    [None, [], "invalid", 123]
)
def test_invalid_filters_configuration(filters):
    with pytest.raises(ValueError, match="dictionary"):
        RoutingRule(
            {
                "name": "Invalid Filters",
                "filters": filters
            },
            SUPPORTED_OUTPUTS
        )


def test_unsupported_filter():
    with pytest.raises(ValueError, match="unsupported filter"):
        RoutingRule(
            {
                "name": "Unsupported Filter",
                "filters": {"unknown": "value"}
            },
            SUPPORTED_OUTPUTS
        )


@pytest.mark.parametrize(
    "key",
    ["source", "event_type"]
)
@pytest.mark.parametrize(
    "value",
    ["", "   ", None, 123, False]
)
def test_invalid_filter_values(key, value):
    with pytest.raises(ValueError, match=f"invalid {key}"):
        RoutingRule(
            {
                "name": "Invalid Filter",
                "filters": {key: value}
            },
            SUPPORTED_OUTPUTS
        )


# Regular expression validation tests

def test_valid_regex_compilation():
    rule = RoutingRule(
        {
            "name": "Authentication Failures",
            "filters": {
                "regex": r"Failed\s+password"
            }
        },
        SUPPORTED_OUTPUTS
    )

    assert isinstance(rule.filters["regex"], re.Pattern)


@pytest.mark.parametrize(
    "pattern",
    ["", "   ", None, 123, False]
)
def test_invalid_regex_values(pattern):
    with pytest.raises(ValueError, match="invalid regex"):
        RoutingRule(
            {
                "name": "Invalid Regex",
                "filters": {"regex": pattern}
            },
            SUPPORTED_OUTPUTS
        )


@pytest.mark.parametrize(
    "pattern",
    ["[", "(", "*invalid"]
)
def test_invalid_regex_syntax(pattern):
    with pytest.raises(ValueError, match="invalid regex"):
        RoutingRule(
            {
                "name": "Malformed Regex",
                "filters": {"regex": pattern}
            },
            SUPPORTED_OUTPUTS
        )


# Output validation tests

@pytest.mark.parametrize(
    "outputs",
    ["splunk", None, 123, {}]
)
def test_invalid_outputs_configuration(outputs):
    with pytest.raises(ValueError, match="must be a list"):
        RoutingRule(
            {
                "name": "Invalid Outputs",
                "outputs": outputs
            },
            SUPPORTED_OUTPUTS
        )


@pytest.mark.parametrize(
    "destination",
    ["unknown", "unsupported", None, 123, ""]
)
def test_unsupported_output(destination):
    with pytest.raises(ValueError, match="unsupported output"):
        RoutingRule(
            {
                "name": "Unsupported Output",
                "outputs": [destination]
            },
            SUPPORTED_OUTPUTS
        )


# Storage validation tests

@pytest.mark.parametrize(
    "store",
    ["true", "false", 1, 0, None, []]
)
def test_invalid_storage_setting(store):
    with pytest.raises(ValueError, match="store must be"):
        RoutingRule(
            {
                "name": "Invalid Storage",
                "store": store
            },
            SUPPORTED_OUTPUTS
        )


# Event matching tests

def test_rule_matches_event():
    rule = RoutingRule(
        {
            "name": "Suricata Alerts",
            "filters": {
                "source": "suricata",
                "event_type": "alert"
            }
        },
        SUPPORTED_OUTPUTS
    )

    event = {"event_type": "alert"}

    assert rule.matches("suricata", event) is True


def test_rule_does_not_match_event():
    rule = RoutingRule(
        {
            "name": "Suricata Alerts",
            "filters": {
                "source": "suricata",
                "event_type": "alert"
            }
        },
        SUPPORTED_OUTPUTS
    )

    event = {"event_type": "dns"}

    assert rule.matches("suricata", event) is False


def test_rule_regex_matching():
    rule = RoutingRule(
        {
            "name": "Failed Authentication",
            "filters": {
                "source": "syslog",
                "regex": "Failed password"
            }
        },
        SUPPORTED_OUTPUTS
    )

    event = {"message": "Failed password for admin"}

    assert rule.matches("syslog", event) is True


def test_rule_without_filters_matches_all():
    rule = RoutingRule(
        {"name": "Match All"},
        SUPPORTED_OUTPUTS
    )

    assert rule.matches("zeek", {}) is True


# Configuration preservation tests

def test_original_configuration_unchanged():
    config = {
        "name": "Original Configuration",
        "filters": {
            "regex": "Failed password"
        },
        "outputs": ["splunk", "splunk"]
    }

    rule = RoutingRule(config, SUPPORTED_OUTPUTS)

    assert config["filters"]["regex"] == "Failed password"
    assert config["outputs"] == ["splunk", "splunk"]
    assert isinstance(rule.filters["regex"], re.Pattern)
    assert rule.outputs == ["splunk"]
