import sys
from pathlib import Path
from threading import Event
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import inputs.suricata as suricata
import inputs.zeek as zeek
import inputs.syslog as syslog


# Suricata reader tests

def test_suricata_reader(monkeypatch, capsys):
    stop = Event()
    reader = Mock()

    reader.read_line.side_effect = [
        None,
        "invalid json",
        "[]",
        '{"event_type": "stats"}',
        '{"event_type": "flow"}',
        '{"event_type": "alert"}',
        '{"event_type": "dns"}'
    ]

    monkeypatch.setattr(
        suricata, "LogReader", lambda path: reader
    )
    monkeypatch.setattr(
        suricata.time, "sleep", lambda seconds: None
    )

    events = suricata.read_suricata("eve.json", stop)

    assert next(events)["event_type"] == "flow"
    assert next(events)["event_type"] == "alert"
    assert next(events)["event_type"] == "dns"

    stop.set()

    assert list(events) == []
    reader.close.assert_called_once()

    assert "Skipped invalid Suricata JSON" in (
        capsys.readouterr().out
    )


# Zeek reader tests

def test_zeek_reader(monkeypatch, capsys):
    stop = Event()

    readers = {
        "conn.log": Mock(),
        "dns.log": Mock(),
        "http.log": Mock()
    }

    readers["conn.log"].read_line.side_effect = [
        None,
        "invalid json",
        '{"uid": "C1"}'
    ]

    readers["dns.log"].read_line.side_effect = [
        None,
        "[]",
        '{"query": "example.com"}'
    ]

    readers["http.log"].read_line.side_effect = [
        None,
        None,
        '{"method": "GET"}'
    ]

    monkeypatch.setattr(
        zeek,
        "LogReader",
        lambda path: readers[path.name]
    )

    sleep = Mock()
    monkeypatch.setattr(zeek.time, "sleep", sleep)

    events = zeek.read_zeek("/tmp/zeek", stop)

    assert next(events)["event_type"] == "conn"
    assert next(events)["event_type"] == "dns"
    assert next(events)["event_type"] == "http"

    stop.set()

    assert list(events) == []

    for reader in readers.values():
        reader.close.assert_called_once()

    sleep.assert_called_once_with(0.1)

    assert "Skipped invalid JSON in conn.log" in (
        capsys.readouterr().out
    )


def test_zeek_stop_during_iteration(monkeypatch):
    stop = Event()
    reader = Mock()

    reader.read_line.return_value = '{"uid": "C1"}'

    monkeypatch.setattr(
        zeek, "LogReader", lambda path: reader
    )

    events = zeek.read_zeek("/tmp/zeek", stop)

    assert next(events)["event_type"] == "conn"

    stop.set()

    assert list(events) == []
    assert reader.close.call_count == 3


# Syslog reader tests

def test_syslog_reader(monkeypatch):
    stop = Event()
    reader = Mock()

    reader.read_line.side_effect = [
        None,
        "invalid",
        "2026-12-07T12:00:00+00:00 ubuntu "
        "sshd[123]: Accepted password for test",
        "2026-12-07T12:00:01+00:00 ubuntu "
        "sudo: test : COMMAND=/usr/bin/ls",
        "2026-12-07T12:00:02+00:00 ubuntu "
        "systemd: Service started"
    ]

    monkeypatch.setattr(
        syslog, "LogReader", lambda path: reader
    )

    monkeypatch.setattr(
        syslog.time, "sleep", lambda seconds: None
    )

    events = syslog.read_syslog("syslog", stop)

    assert next(events)["event_type"] == "authentication"
    assert next(events)["event_type"] == "sudo"
    assert next(events)["event_type"] == "system"

    stop.set()

    assert list(events) == []
    reader.close.assert_called_once()
