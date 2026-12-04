import json
import stat
import sys
import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from outputs.wazuh import send_to_wazuh

def sample_event():
    return {
        "class_uid": 4001,
        "category_uid": 4,
        "activity_id": 1,
        "type_uid": 400101,
        "severity_id": 1,
        "time": 1796385600000,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Suricata"
            }
        }
    }


def test_wazuh_creates_file(tmp_path):
    path = tmp_path / "data" / "wazuh_events.jsonl"

    send_to_wazuh(sample_event(), {"path": str(path)})

    assert path.exists()


def test_wazuh_preserves_event(tmp_path):
    path = tmp_path / "wazuh_events.jsonl"
    event = sample_event()

    send_to_wazuh(event, {"path": str(path)})

    saved_event = json.loads(path.read_text())

    assert saved_event == event


def test_wazuh_appends_events(tmp_path):
    path = tmp_path / "wazuh_events.jsonl"

    event1 = sample_event()
    event2 = sample_event()
    event2["severity_id"] = 2

    config = {"path": str(path)}

    send_to_wazuh(event1, config)
    send_to_wazuh(event2, config)

    events = [
        json.loads(line)
        for line in path.read_text().splitlines()
    ]

    assert len(events) == 2
    assert events[0] == event1
    assert events[1] == event2


def test_wazuh_file_permissions(tmp_path):
    path = tmp_path / "wazuh_events.jsonl"

    send_to_wazuh(sample_event(), {"path": str(path)})

    permissions = stat.S_IMODE(path.stat().st_mode)

    assert permissions == 0o600


def test_wazuh_write_error(tmp_path):
    path = tmp_path / "directory"
    path.mkdir()

    with pytest.raises(OSError):
        send_to_wazuh(sample_event(), {"path": str(path)})
