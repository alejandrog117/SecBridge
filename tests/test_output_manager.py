import json
import sys
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from outputs.manager import OutputManager, OUTPUT_HANDLERS
from outputs.wazuh import send_to_wazuh

def test_enabled_output(monkeypatch):
    handler = Mock()
    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", handler)

    config = {
        "splunk": {"enabled": True}
    }

    manager = OutputManager(config)

    assert manager.start() == 1
    assert "splunk" in manager.outputs


def test_disabled_output():
    config = {
        "splunk": {"enabled": False}
    }

    manager = OutputManager(config)

    assert manager.start() == 0
    assert not manager.outputs


def test_unsupported_output():
    config = {
        "unsupported": {"enabled": True}
    }

    manager = OutputManager(config)

    assert manager.start() == 0


def test_invalid_output_config():
    config = {
        "splunk": None
    }

    manager = OutputManager(config)

    assert manager.start() == 0


def test_event_forwarding(monkeypatch):
    handler = Mock()
    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", handler)

    config = {
        "splunk": {"enabled": True}
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)
    manager.start()
    manager.send(event)

    handler.assert_called_once_with(
        event, config["splunk"]
    )


def test_multiple_outputs(monkeypatch):
    first = Mock()
    second = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", first)
    monkeypatch.setitem(OUTPUT_HANDLERS, "wazuh", second)

    config = {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": True}
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)

    assert manager.start() == 2

    manager.send(event)

    first.assert_called_once_with(
        event, config["splunk"]
    )

    second.assert_called_once_with(
        event, config["wazuh"]
    )


def test_output_failure_isolation(monkeypatch):
    first = Mock(side_effect=RuntimeError("Connection failed"))
    second = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", first)
    monkeypatch.setitem(OUTPUT_HANDLERS, "wazuh", second)

    config = {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": True}
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)
    manager.start()
    manager.send(event)

    first.assert_called_once_with(
        event, config["splunk"]
    )

    second.assert_called_once_with(
        event, config["wazuh"]
    )

def test_wazuh_only(tmp_path):
    path = tmp_path / "wazuh_events.jsonl"

    config = {
        "splunk": {"enabled": False},
        "wazuh": {
            "enabled": True,
            "path": str(path)
        }
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)

    assert OUTPUT_HANDLERS["wazuh"] is send_to_wazuh
    assert manager.start() == 1
    assert "wazuh" in manager.outputs
    assert "splunk" not in manager.outputs

    manager.send(event)

    assert json.loads(path.read_text()) == event

def test_splunk_and_wazuh(monkeypatch, tmp_path):
    splunk_handler = Mock()

    monkeypatch.setitem(
        OUTPUT_HANDLERS, "splunk", splunk_handler
    )

    path = tmp_path / "wazuh_events.jsonl"

    config = {
        "splunk": {"enabled": True},
        "wazuh": {
            "enabled": True,
            "path": str(path)
        }
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)

    assert manager.start() == 2

    manager.send(event)

    splunk_handler.assert_called_once_with(
        event, config["splunk"]
    )

    assert json.loads(path.read_text()) == event

def test_wazuh_disabled(monkeypatch, tmp_path):
    splunk_handler = Mock()

    monkeypatch.setitem(
        OUTPUT_HANDLERS, "splunk", splunk_handler
    )

    path = tmp_path / "wazuh_events.jsonl"

    config = {
        "splunk": {"enabled": True},
        "wazuh": {
            "enabled": False,
            "path": str(path)
        }
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)

    assert manager.start() == 1

    manager.send(event)

    splunk_handler.assert_called_once_with(
        event, config["splunk"]
    )

    assert not path.exists()

def test_selective_forwarding(monkeypatch):
    """Forward events only to selected destinations."""

    splunk = Mock()
    wazuh = Mock()
    graylog = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", splunk)
    monkeypatch.setitem(OUTPUT_HANDLERS, "wazuh", wazuh)
    monkeypatch.setitem(OUTPUT_HANDLERS, "graylog", graylog)

    config = {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": True},
        "graylog": {"enabled": True}
    }

    manager = OutputManager(config)

    assert manager.start() == 3

    event = {"class_uid": 4001}

    manager.send(event, ["splunk", "graylog"])

    splunk.assert_called_once_with(event, config["splunk"])
    graylog.assert_called_once_with(event, config["graylog"])
    wazuh.assert_not_called()


def test_empty_destinations(monkeypatch):
    """Prevent forwarding when no destinations are selected."""

    splunk = Mock()
    wazuh = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", splunk)
    monkeypatch.setitem(OUTPUT_HANDLERS, "wazuh", wazuh)

    config = {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": True}
    }

    manager = OutputManager(config)
    manager.start()

    manager.send({"class_uid": 4001}, [])

    splunk.assert_not_called()
    wazuh.assert_not_called()


def test_routing_respects_disabled_outputs(monkeypatch):
    """Prevent routing from activating disabled outputs."""

    splunk = Mock()
    wazuh = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", splunk)
    monkeypatch.setitem(OUTPUT_HANDLERS, "wazuh", wazuh)

    config = {
        "splunk": {"enabled": True},
        "wazuh": {"enabled": False}
    }

    manager = OutputManager(config)

    assert manager.start() == 1

    event = {"class_uid": 4001}

    manager.send(event, ["splunk", "wazuh"])

    splunk.assert_called_once_with(event, config["splunk"])
    wazuh.assert_not_called()
