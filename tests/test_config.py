from pathlib import Path

import pytest
import src.config_loader as config_loader
from src.config_loader import load_config, resolve_path, PROJECT_ROOT


EXAMPLE_CONFIG = PROJECT_ROOT / "config" / "config.example.yaml"


def test_config_loads():
    config = load_config(EXAMPLE_CONFIG)

    assert "inputs" in config
    assert "storage" in config
    assert "outputs" in config


def test_suricata_config():
    config = load_config(EXAMPLE_CONFIG)

    suricata = config["inputs"]["suricata"]

    assert isinstance(suricata["enabled"], bool)
    assert isinstance(suricata["path"], str)


def test_storage_config():
    config = load_config(EXAMPLE_CONFIG)

    storage = config["storage"]

    assert isinstance(storage["enabled"], bool)
    assert isinstance(storage["path"], str)


def test_splunk_config():
    config = load_config(EXAMPLE_CONFIG)

    splunk = config["outputs"]["splunk"]

    assert isinstance(splunk["enabled"], bool)
    assert isinstance(splunk["url"], str)
    assert isinstance(splunk["token_env"], str)
    assert isinstance(splunk["verify_ssl"], bool)


def test_resolve_path():
    path = resolve_path("data/test_events.jsonl")

    assert path.is_absolute()
    assert path == PROJECT_ROOT / "data" / "test_events.jsonl"


def test_absolute_path():
    path = resolve_path("/var/log/suricata/eve.json")

    assert path == Path("/var/log/suricata/eve.json").resolve()


def test_custom_config(tmp_path):
    config_file = tmp_path / "custom.yaml"

    config_file.write_text(
        "inputs: {}\nstorage: {}\noutputs: {}\n",
        encoding="utf-8"
    )

    config = load_config(config_file)

    assert config == {
        "inputs": {},
        "storage": {},
        "outputs": {}
    }


def test_missing_config(tmp_path):
    missing_file = tmp_path / "missing.yaml"

    with pytest.raises(FileNotFoundError):
        load_config(missing_file)


def test_invalid_config(tmp_path):
    invalid_file = tmp_path / "invalid.yaml"

    invalid_file.write_text(
        "inputs: {}\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        load_config(invalid_file)


def test_example_config_fallback(tmp_path, monkeypatch):
    monkeypatch.setattr(
        config_loader,
        "DEFAULT_CONFIG",
        tmp_path / "missing.yaml"
    )

    assert load_config() == load_config(EXAMPLE_CONFIG)

def test_invalid_routing_section(tmp_path):
    """Reject routing configurations that are not dictionaries."""

    config_file = tmp_path / "config.yaml"

    config_file.write_text(
        "inputs: {}\n"
        "storage: {}\n"
        "outputs: {}\n"
        "routing: invalid\n",
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="Invalid configuration section: routing"
    ):
        load_config(config_file)
