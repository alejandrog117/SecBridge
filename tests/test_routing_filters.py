import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from routing.filters import (
    match_source,
    match_event_type,
    match_regex,
    matches_filters
)


# Source filtering tests

def test_source_match():
    assert match_source("suricata", "suricata") is True


def test_source_mismatch():
    assert match_source("suricata", "zeek") is False


def test_source_not_specified():
    assert match_source("syslog", None) is True


# Event type filtering tests

def test_event_type_match():
    event = {"event_type": "alert"}

    assert match_event_type(event, "alert") is True


def test_event_type_mismatch():
    event = {"event_type": "dns"}

    assert match_event_type(event, "alert") is False


def test_event_type_not_specified():
    event = {"event_type": "flow"}

    assert match_event_type(event, None) is True


def test_event_type_missing():
    event = {}

    assert match_event_type(event, "dns") is False


# Regular expression filtering tests

def test_regex_match():
    event = {"message": "Failed password for admin"}

    assert match_regex(event, "Failed password") is True


def test_regex_mismatch():
    event = {"message": "Accepted password for admin"}

    assert match_regex(event, "Failed password") is False


def test_regex_not_specified():
    event = {"message": "System started"}

    assert match_regex(event, None) is True


def test_compiled_regex():
    event = {"message": "Failed password for admin"}
    pattern = re.compile(r"Failed\s+password")

    assert match_regex(event, pattern) is True


def test_regex_case_insensitive():
    event = {"message": "FAILED PASSWORD"}
    pattern = re.compile("failed password", re.IGNORECASE)

    assert match_regex(event, pattern) is True


def test_regex_nested_event():
    event = {
        "alert": {
            "signature": "Suspicious DNS Activity"
        }
    }

    assert match_regex(event, "Suspicious DNS") is True


# Combined filtering tests

def test_all_filters_match():
    event = {
        "event_type": "authentication",
        "message": "Failed password for admin"
    }

    filters = {
        "source": "syslog",
        "event_type": "authentication",
        "regex": "Failed password"
    }

    assert matches_filters("syslog", event, filters) is True


def test_combined_source_mismatch():
    event = {"event_type": "dns"}

    filters = {
        "source": "suricata",
        "event_type": "dns"
    }

    assert matches_filters("zeek", event, filters) is False


def test_combined_event_type_mismatch():
    event = {"event_type": "flow"}

    filters = {
        "source": "suricata",
        "event_type": "alert"
    }

    assert matches_filters("suricata", event, filters) is False


def test_combined_regex_mismatch():
    event = {
        "event_type": "authentication",
        "message": "Accepted password"
    }

    filters = {
        "source": "syslog",
        "event_type": "authentication",
        "regex": "Failed password"
    }

    assert matches_filters("syslog", event, filters) is False


def test_empty_filters_match_all():
    event = {"event_type": "dns"}

    assert matches_filters("zeek", event, {}) is True


@pytest.mark.parametrize(
    "source",
    ["suricata", "zeek", "syslog"]
)
def test_supported_sources(source):
    event = {"event_type": "test"}

    assert matches_filters(
        source,
        event,
        {"source": source}
    ) is True
