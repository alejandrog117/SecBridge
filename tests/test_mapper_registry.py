import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocsf.mappers.registry import normalize_event
from test_secbridge import generate_events
from test_zeek import generate_zeek_events
from test_syslog import generate_syslog_events

@pytest.mark.parametrize(
    "name,event,mapper,expected_class",
    generate_events(),
    ids=["flow", "alert", "dns"]
)
def test_suricata_registry(
    name, event, mapper, expected_class
):
    normalized = normalize_event("suricata", event)

    assert normalized["class_uid"] == expected_class
    assert normalized == mapper(event)


@pytest.mark.parametrize(
    "name,event,mapper,expected_class",
    generate_zeek_events(),
    ids=["conn", "dns", "http"]
)
def test_zeek_registry(
    name, event, mapper, expected_class
):
    normalized = normalize_event("zeek", event)

    assert normalized["class_uid"] == expected_class
    assert normalized == mapper(event)


def test_unsupported_source():
    event = {"event_type": "dns"}

    with pytest.raises(
        ValueError,
        match="Unsupported event: unsupported/dns"
    ):
        normalize_event("unsupported", event)


def test_unsupported_event_type():
    event = {"event_type": "unsupported"}

    with pytest.raises(
        ValueError,
        match="Unsupported event: suricata/unsupported"
    ):
        normalize_event("suricata", event)


def test_missing_event_type():
    event = {}

    with pytest.raises(
        ValueError,
        match="Unsupported event: zeek/None"
    ):
        normalize_event("zeek", event)


@pytest.mark.parametrize(
    "name,event,mapper,expected_class",
    generate_syslog_events(),
    ids=[
        "ssh-password-success",
        "ssh-publickey-success",
        "ssh-password-failure",
        "ssh-invalid-user",
        "pam-session-opened",
        "pam-session-closed",
        "pam-authentication-failure",
        "sudo-command",
        "system-event",
        "remote-syslog"
    ]
)
def test_syslog_registry(
    name, event, mapper, expected_class
):
    normalized = normalize_event("syslog", event)

    assert normalized["class_uid"] == expected_class
    assert normalized == mapper(event)


def test_syslog_unsupported_event_type():
    event = {"event_type": "unsupported"}

    with pytest.raises(
        ValueError,
        match="Unsupported event: syslog/unsupported"
    ):
        normalize_event("syslog", event)


def test_syslog_missing_event_type():
    event = {}

    with pytest.raises(
        ValueError,
        match="Unsupported event: syslog/None"
    ):
        normalize_event("syslog", event)
