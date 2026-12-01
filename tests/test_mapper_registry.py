import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocsf.mappers.registry import normalize_event
from test_secbridge import generate_events
from test_zeek import generate_zeek_events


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
