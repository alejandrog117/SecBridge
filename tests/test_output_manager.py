import sys
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from outputs.manager import OutputManager, OUTPUT_HANDLERS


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
    monkeypatch.setitem(OUTPUT_HANDLERS, "test_output", second)

    config = {
        "splunk": {"enabled": True},
        "test_output": {"enabled": True}
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)

    assert manager.start() == 2

    manager.send(event)

    first.assert_called_once_with(
        event, config["splunk"]
    )

    second.assert_called_once_with(
        event, config["test_output"]
    )


def test_output_failure_isolation(monkeypatch):
    first = Mock(side_effect=RuntimeError("Connection failed"))
    second = Mock()

    monkeypatch.setitem(OUTPUT_HANDLERS, "splunk", first)
    monkeypatch.setitem(OUTPUT_HANDLERS, "test_output", second)

    config = {
        "splunk": {"enabled": True},
        "test_output": {"enabled": True}
    }

    event = {"class_uid": 4001}

    manager = OutputManager(config)
    manager.start()
    manager.send(event)

    first.assert_called_once_with(
        event, config["splunk"]
    )

    second.assert_called_once_with(
        event, config["test_output"]
    )
