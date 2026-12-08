import sys
import subprocess
from pathlib import Path
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocsf import validator


def test_missing_schema(monkeypatch, tmp_path):
    monkeypatch.setattr(
        validator, "SCHEMA_PATH", tmp_path / "missing.json"
    )

    with pytest.raises(FileNotFoundError, match="OCSF schema"):
        validator.check_ocsf_dependencies()


def test_missing_toolkit(monkeypatch, tmp_path):
    schema = tmp_path / "schema.json"
    schema.touch()

    monkeypatch.setattr(validator, "SCHEMA_PATH", schema)
    monkeypatch.setattr(
        validator, "TOOLKIT_PATH", tmp_path / "missing-toolkit"
    )

    with pytest.raises(FileNotFoundError, match="OCSF Toolkit"):
        validator.check_ocsf_dependencies()


def test_dependencies_available(monkeypatch, tmp_path):
    schema = tmp_path / "schema.json"
    toolkit = tmp_path / "ocsf-toolkit"

    schema.touch()
    toolkit.touch()

    monkeypatch.setattr(validator, "SCHEMA_PATH", schema)
    monkeypatch.setattr(validator, "TOOLKIT_PATH", toolkit)

    validator.check_ocsf_dependencies()


def test_successful_validation(monkeypatch):
    monkeypatch.setattr(
        validator, "check_ocsf_dependencies", Mock()
    )

    run = Mock(return_value=Mock(returncode=0))
    monkeypatch.setattr(validator.subprocess, "run", run)

    assert validator.validate_ocsf_event({"class_uid": 4001})
    run.assert_called_once()


def test_failed_validation(monkeypatch, capsys):
    monkeypatch.setattr(
        validator, "check_ocsf_dependencies", Mock()
    )

    monkeypatch.setattr(
        validator.subprocess,
        "run",
        Mock(return_value=Mock(
            returncode=1,
            stdout="Invalid event",
            stderr="Validation error"
        ))
    )

    assert validator.validate_ocsf_event({}) is False

    output = capsys.readouterr().out

    assert "OCSF validation failed" in output
    assert "Invalid event" in output
    assert "Validation error" in output


def test_validation_timeout(monkeypatch, capsys):
    monkeypatch.setattr(
        validator, "check_ocsf_dependencies", Mock()
    )

    monkeypatch.setattr(
        validator.subprocess,
        "run",
        Mock(side_effect=subprocess.TimeoutExpired(
            cmd="ocsf-toolkit", timeout=60
        ))
    )

    assert validator.validate_ocsf_event({}) is False
    assert "OCSF validation error" in capsys.readouterr().out
