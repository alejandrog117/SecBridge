import json
import sys
import runpy
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import secbridge


@pytest.fixture
def environment(monkeypatch, tmp_path):
    """Prepare an isolated SecBridge environment."""

    storage_file = tmp_path / "data" / "normalized.jsonl"

    config = {
        "inputs": {},
        "outputs": {},
        "storage": {
            "enabled": True,
            "path": str(storage_file)
        }
    }

    event = {"event_type": "flow"}
    normalized = {"class_uid": 4001}

    input_manager = MagicMock()
    input_manager.start.return_value = 1
    input_manager.read_events.return_value = [
        ("suricata", event)
    ]

    output_manager = MagicMock()
    output_manager.start.return_value = 1

    monkeypatch.setattr(
        secbridge, "load_config", lambda: config
    )

    monkeypatch.setattr(
        secbridge, "resolve_path", Path
    )

    monkeypatch.setattr(
        secbridge, "check_ocsf_dependencies", MagicMock()
    )

    monkeypatch.setattr(
        secbridge, "InputManager",
        lambda config: input_manager
    )

    monkeypatch.setattr(
        secbridge, "OutputManager",
        lambda config: output_manager
    )

    monkeypatch.setattr(
        secbridge, "normalize_event",
        MagicMock(return_value=normalized)
    )

    monkeypatch.setattr(
        secbridge, "validate_ocsf_event",
        MagicMock(return_value=True)
    )

    return {
        "config": config,
        "storage_file": storage_file,
        "event": event,
        "normalized": normalized,
        "input": input_manager,
        "output": output_manager
    }


def test_successful_processing(environment):
    """Save and forward a valid event."""

    secbridge.main()

    path = environment["storage_file"]

    assert path.exists()
    assert path.stat().st_mode & 0o777 == 0o600

    saved = json.loads(path.read_text())

    assert saved == environment["normalized"]

    secbridge.normalize_event.assert_called_once_with(
        "suricata", environment["event"]
    )

    secbridge.validate_ocsf_event.assert_called_once_with(
        environment["normalized"]
    )

    environment["output"].send.assert_called_once_with(
        environment["normalized"]
    )

    environment["input"].stop.assert_called_once()


def test_missing_ocsf_dependencies(environment, capsys):
    """Stop when OCSF dependencies are missing."""

    secbridge.check_ocsf_dependencies.side_effect = (
        FileNotFoundError("OCSF toolkit missing")
    )

    secbridge.main()

    output = capsys.readouterr().out

    assert "OCSF toolkit missing" in output
    assert "setup_ocsf.sh" in output

    environment["input"].start.assert_not_called()
    environment["output"].send.assert_not_called()


def test_storage_disabled(environment, capsys):
    """Forward events without local storage."""

    environment["config"]["storage"]["enabled"] = False

    secbridge.main()

    assert not environment["storage_file"].exists()
    assert "Local storage disabled" in capsys.readouterr().out

    environment["output"].send.assert_called_once_with(
        environment["normalized"]
    )


def test_storage_setup_error(environment, monkeypatch, capsys):
    """Continue forwarding if storage setup fails."""

    monkeypatch.setattr(
        secbridge,
        "resolve_path",
        MagicMock(side_effect=PermissionError("Access denied"))
    )

    secbridge.main()

    assert "Storage setup error" in capsys.readouterr().out

    environment["output"].send.assert_called_once_with(
        environment["normalized"]
    )


def test_no_destinations(environment, capsys):
    """Warn when no destinations are enabled."""

    environment["config"]["storage"]["enabled"] = False
    environment["output"].start.return_value = 0

    secbridge.main()

    assert "No destinations available" in capsys.readouterr().out


def test_no_inputs(environment, capsys):
    """Stop when no supported inputs are enabled."""

    environment["input"].start.return_value = 0

    secbridge.main()

    assert "No supported inputs enabled" in capsys.readouterr().out

    environment["input"].read_events.assert_not_called()
    environment["input"].stop.assert_called_once()
    environment["output"].send.assert_not_called()


def test_normalization_error(environment, capsys):
    """Skip events that cannot be normalized."""

    secbridge.normalize_event.side_effect = ValueError(
        "Invalid event"
    )

    secbridge.main()

    assert "normalization error" in capsys.readouterr().out

    secbridge.validate_ocsf_event.assert_not_called()
    environment["output"].send.assert_not_called()

    assert environment["storage_file"].read_text() == ""


def test_validation_failure(environment, capsys):
    """Reject events that fail OCSF validation."""

    secbridge.validate_ocsf_event.return_value = False

    secbridge.main()

    assert "failed OCSF validation" in capsys.readouterr().out

    environment["output"].send.assert_not_called()

    assert environment["storage_file"].read_text() == ""


def test_storage_write_error(environment, monkeypatch, capsys):
    """Continue forwarding if writing to storage fails."""

    monkeypatch.setattr(
        secbridge,
        "open",
        MagicMock(side_effect=OSError("Write failed")),
        raising=False
    )

    secbridge.main()

    assert "Storage error" in capsys.readouterr().out

    environment["output"].send.assert_called_once_with(
        environment["normalized"]
    )


def test_keyboard_interrupt(environment, capsys):
    """Shut down cleanly when interrupted."""

    environment["input"].read_events.side_effect = (
        KeyboardInterrupt()
    )

    secbridge.main()

    assert "Shutting down" in capsys.readouterr().out

    environment["input"].stop.assert_called_once()


def test_main_entry_point(environment, monkeypatch):
    """Verify that the application can run as a script."""

    import config_loader
    import ocsf.validator

    monkeypatch.setattr(
        config_loader,
        "load_config",
        lambda: environment["config"]
    )

    check = MagicMock(
        side_effect=FileNotFoundError("Test dependency missing")
    )

    monkeypatch.setattr(
        ocsf.validator,
        "check_ocsf_dependencies",
        check
    )

    monkeypatch.setattr(
        sys, "argv", ["secbridge.py"]
    )

    runpy.run_path(
        str(ROOT / "src" / "secbridge.py"),
        run_name="__main__"
    )

    check.assert_called_once()

def test_custom_config(environment, monkeypatch, tmp_path):
    """Load a custom configuration file."""

    config_path = str(tmp_path / "custom.yaml")

    loader = MagicMock(
        return_value=environment["config"]
    )

    monkeypatch.setattr(
        secbridge, "load_config", loader
    )

    secbridge.main(config_path)

    loader.assert_called_once_with(config_path)

    environment["output"].send.assert_called_once_with(
        environment["normalized"]
    )


def test_cli_custom_config(monkeypatch, tmp_path):
    """Pass the configuration argument to main."""

    config_path = str(tmp_path / "custom.yaml")

    main = MagicMock()

    monkeypatch.setattr(secbridge, "main", main)

    monkeypatch.setattr(
        sys,
        "argv",
        ["secbridge.py", "--config", config_path]
    )

    secbridge.cli()

    main.assert_called_once_with(config_path)

def test_routing_enabled(environment, capsys):
    """Route a validated event to selected destinations."""

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Suricata Flow",
                "filters": {
                    "source": "suricata",
                    "event_type": "flow"
                },
                "outputs": ["splunk", "wazuh"],
                "store": True
            }
        ]
    }

    secbridge.main()

    captured = capsys.readouterr()

    assert "Rules-based routing enabled" in captured.out

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        ["splunk", "wazuh"]
    )

    saved = json.loads(
        environment["storage_file"].read_text()
    )

    assert saved == environment["normalized"]


def test_routing_without_storage(environment):
    """Forward an event without saving it locally."""

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Forward Only",
                "filters": {"source": "suricata"},
                "outputs": ["splunk"],
                "store": False
            }
        ]
    }

    secbridge.main()

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        ["splunk"]
    )

    assert environment["storage_file"].read_text() == ""


def test_routing_storage_only(environment):
    """Store an event without selecting SIEM destinations."""

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Storage Only",
                "filters": {"event_type": "flow"},
                "outputs": [],
                "store": True
            }
        ]
    }

    secbridge.main()

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        []
    )

    saved = json.loads(
        environment["storage_file"].read_text()
    )

    assert saved == environment["normalized"]


def test_routing_unmatched_event(environment):
    """Apply default routing to unmatched events."""

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Zeek Only",
                "filters": {"source": "zeek"},
                "outputs": ["splunk"],
                "store": False
            }
        ],
        "default": {
            "outputs": ["graylog"],
            "store": True
        }
    }

    secbridge.main()

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        ["graylog"]
    )

    saved = json.loads(
        environment["storage_file"].read_text()
    )

    assert saved == environment["normalized"]


def test_routing_discard_event(environment):
    """Discard matching events without storage or forwarding."""

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Discard Flow",
                "filters": {"event_type": "flow"},
                "outputs": [],
                "store": False
            }
        ]
    }

    secbridge.main()

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        []
    )

    assert environment["storage_file"].read_text() == ""


def test_routing_respects_global_storage(environment):
    """Prevent routing from overriding disabled storage."""

    environment["config"]["storage"]["enabled"] = False

    environment["config"]["routing"] = {
        "enabled": True,
        "rules": [
            {
                "name": "Storage Requested",
                "filters": {"source": "suricata"},
                "outputs": ["splunk"],
                "store": True
            }
        ]
    }

    secbridge.main()

    assert not environment["storage_file"].exists()

    environment["output"].send.assert_called_once_with(
        environment["normalized"],
        ["splunk"]
    )
