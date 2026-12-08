import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inputs.manager import InputManager, INPUT_READERS


def mock_suricata_reader(path, stop_event):
    yield {"event_type": "flow"}
    yield {"event_type": "dns"}


def mock_zeek_reader(path, stop_event):
    yield {"event_type": "conn"}
    yield {"event_type": "dns"}
    yield {"event_type": "http"}

def mock_syslog_reader(path, stop_event):
    yield {
        "event_type": "authentication",
        "path": path
    }

    yield {
        "event_type": "system",
        "path": path
    }


def setup_mock_readers(monkeypatch):
    monkeypatch.setitem(
        INPUT_READERS, "suricata", mock_suricata_reader
    )

    monkeypatch.setitem(
        INPUT_READERS, "zeek", mock_zeek_reader
    )

    monkeypatch.setitem(
        INPUT_READERS, "syslog", mock_syslog_reader
    )


def generate_config(suricata=True, zeek=True):
    return {
        "suricata": {
            "enabled": suricata,
            "path": "/tmp/suricata.json"
        },
        "zeek": {
            "enabled": zeek,
            "path": "/tmp/zeek/"
        }
    }


def test_multiple_inputs(monkeypatch):
    setup_mock_readers(monkeypatch)

    manager = InputManager(generate_config())

    try:
        assert manager.start() == 2

        events = list(manager.read_events())

        assert len(events) == 5

        sources = {source for source, event in events}

        assert sources == {"suricata", "zeek"}

    finally:
        manager.stop()


def test_suricata_only(monkeypatch):
    setup_mock_readers(monkeypatch)

    manager = InputManager(
        generate_config(suricata=True, zeek=False)
    )

    try:
        assert manager.start() == 1

        events = list(manager.read_events())

        assert len(events) == 2
        assert all(
            source == "suricata"
            for source, event in events
        )

    finally:
        manager.stop()


def test_zeek_only(monkeypatch):
    setup_mock_readers(monkeypatch)

    manager = InputManager(
        generate_config(suricata=False, zeek=True)
    )

    try:
        assert manager.start() == 1

        events = list(manager.read_events())

        assert len(events) == 3
        assert all(
            source == "zeek"
            for source, event in events
        )

    finally:
        manager.stop()


def test_all_inputs_disabled():
    manager = InputManager(
        generate_config(suricata=False, zeek=False)
    )

    try:
        assert manager.start() == 0
        assert list(manager.read_events()) == []

    finally:
        manager.stop()


def test_unsupported_input():
    config = {
        "unsupported": {
            "enabled": True,
            "path": "/tmp/unsupported.log"
        }
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 0

    finally:
        manager.stop()


def test_graceful_shutdown(monkeypatch):
    def waiting_reader(path, stop_event):
        yield {"event_type": "flow"}

        while not stop_event.wait(0.01):
            pass

    monkeypatch.setitem(
        INPUT_READERS, "suricata", waiting_reader
    )

    manager = InputManager(
        generate_config(suricata=True, zeek=False)
    )

    try:
        assert manager.start() == 1

        source, event = manager.queue.get(timeout=2)

        assert source == "suricata"

    finally:
        manager.stop()

    assert manager.stop_event.is_set()

    assert all(
        not worker.is_alive()
        for worker in manager.workers
    )

def test_syslog_single_path(monkeypatch):
    setup_mock_readers(monkeypatch)

    config = {
        "syslog": {
            "enabled": True,
            "path": "/tmp/syslog"
        }
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 1

        events = list(manager.read_events())

        assert len(events) == 2

        assert all(
            source == "syslog"
            for source, event in events
        )

        assert all(
            event["path"] == "/tmp/syslog"
            for source, event in events
        )

    finally:
        manager.stop()


def test_syslog_multiple_paths(monkeypatch):
    setup_mock_readers(monkeypatch)

    paths = [
        "/tmp/syslog",
        "/tmp/auth.log",
        "/tmp/remote.log"
    ]

    config = {
        "syslog": {
            "enabled": True,
            "paths": paths
        }
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 3

        events = list(manager.read_events())

        assert len(events) == 6

        assert all(
            source == "syslog"
            for source, event in events
        )

        received_paths = {
            event["path"]
            for source, event in events
        }

        assert received_paths == set(paths)

        for path in paths:
            assert sum(
                event["path"] == path
                for source, event in events
            ) == 2

    finally:
        manager.stop()


def test_all_supported_inputs(monkeypatch):
    setup_mock_readers(monkeypatch)

    config = generate_config()

    config["syslog"] = {
        "enabled": True,
        "paths": [
            "/tmp/syslog",
            "/tmp/auth.log",
            "/tmp/remote.log"
        ]
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 5

        events = list(manager.read_events())

        assert len(events) == 11

        sources = {
            source for source, event in events
        }

        assert sources == {
            "suricata",
            "zeek",
            "syslog"
        }

        assert sum(
            source == "suricata"
            for source, event in events
        ) == 2

        assert sum(
            source == "zeek"
            for source, event in events
        ) == 3

        assert sum(
            source == "syslog"
            for source, event in events
        ) == 6

    finally:
        manager.stop()


def test_syslog_disabled(monkeypatch):
    setup_mock_readers(monkeypatch)

    config = {
        "syslog": {
            "enabled": False,
            "path": "/tmp/syslog"
        }
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 0
        assert list(manager.read_events()) == []

    finally:
        manager.stop()


def test_syslog_invalid_paths():
    invalid_paths = [
        [],
        "",
        "/tmp/syslog",
        [None],
        [""],
        ["   "],
        [123],
        ["/tmp/syslog", None]
    ]

    for paths in invalid_paths:
        config = {
            "syslog": {
                "enabled": True,
                "paths": paths
            }
        }

        manager = InputManager(config)

        try:
            assert manager.start() == 0

        finally:
            manager.stop()


def test_syslog_missing_path():
    config = {
        "syslog": {
            "enabled": True
        }
    }

    manager = InputManager(config)

    try:
        assert manager.start() == 0

    finally:
        manager.stop()

def test_worker_full_queue():
    from queue import Full
    from unittest.mock import Mock

    manager = InputManager({})
    event = {"event_type": "flow"}

    def reader(path, stop_event):
        yield event

    def put_event(*args, **kwargs):
        manager.stop_event.set()
        raise Full

    manager.queue.put = Mock(side_effect=put_event)

    manager._worker("suricata", reader, "test.log")

    assert manager.stop_event.is_set()
    manager.queue.put.assert_called_once()


def test_worker_input_error(capsys):
    manager = InputManager({})

    def reader(path, stop_event):
        yield {"event_type": "flow"}
        raise RuntimeError("Test input failure")

    manager._worker("suricata", reader, "test.log")

    assert "suricata input error" in capsys.readouterr().out
    assert manager.queue.get_nowait() == (
        "suricata", {"event_type": "flow"}
    )
