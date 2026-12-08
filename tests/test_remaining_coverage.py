import sys
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import config_loader

from ocsf.mappers.suricata.dns import map_suricata_dns
from ocsf.mappers.zeek.dns import map_zeek_dns
from ocsf.mappers.zeek.http import map_zeek_http
from outputs.graylog import send_to_graylog


# Configuration tests

def test_load_default_config(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"

    path.write_text(
        "inputs: {}\n"
        "storage: {}\n"
        "outputs: {}\n"
    )

    monkeypatch.setattr(
        config_loader, "DEFAULT_CONFIG", path
    )

    config = config_loader.load_config()

    assert config == {
        "inputs": {},
        "storage": {},
        "outputs": {}
    }


def test_config_not_mapping(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("- invalid\n- configuration\n")

    with pytest.raises(ValueError, match="YAML mapping"):
        config_loader.load_config(path)


# Suricata DNS tests

def test_suricata_dns_unknown_activity():
    event = {
        "timestamp": "2026-12-07T12:00:00.000000+0000",
        "flow_id": 12345,
        "src_ip": "192.168.1.10",
        "dest_ip": "192.168.1.1",
        "dns": {
            "type": "unknown",
            "rrname": "example.com",
            "rrtype": "A"
        }
    }

    result = map_suricata_dns(event)

    assert result["activity_id"] == 0
    assert result["type_uid"] == 400300
    assert result["query"]["hostname"] == "example.com"


# Zeek DNS tests

def test_zeek_dns_request():
    event = {
        "ts": 1796644800.0,
        "uid": "DNS001",
        "id.orig_h": "192.168.1.10",
        "id.resp_h": "192.168.1.1",
        "query": "example.com",
        "qtype_name": "A"
    }

    result = map_zeek_dns(event)

    assert result["activity_id"] == 1
    assert result["type_uid"] == 400301
    assert result["query"]["hostname"] == "example.com"


def test_zeek_dns_unknown_activity():
    event = {
        "ts": 1796644800.0,
        "uid": "DNS002",
        "id.orig_h": "192.168.1.10",
        "id.resp_h": "192.168.1.1"
    }

    result = map_zeek_dns(event)

    assert result["activity_id"] == 0
    assert result["type_uid"] == 400300
    assert "query" not in result


# Zeek HTTP tests

def test_zeek_http_unknown_method():
    event = {
        "ts": 1796644800.0,
        "uid": "HTTP001",
        "id.orig_h": "192.168.1.10",
        "id.resp_h": "192.168.1.1",
        "method": "CUSTOM"
    }

    result = map_zeek_http(event)

    assert result["activity_id"] == 99
    assert result["type_uid"] == 400299
    assert result["activity_name"] == "CUSTOM"
    assert result["http_request"]["http_method"] == "CUSTOM"


def test_zeek_http_missing_information():
    event = {
        "ts": 1796644800.0,
        "uid": "HTTP002",
        "id.orig_h": "192.168.1.10",
        "id.resp_h": "192.168.1.1"
    }

    with pytest.raises(
        ValueError,
        match="no HTTP request or response information"
    ):
        map_zeek_http(event)


# Graylog tests

def test_graylog_small_message_without_chunking():
    event = {
        "class_uid": 4001,
        "category_uid": 4,
        "severity_id": 1
    }

    config = {
        "host": "localhost",
        "port": 12201,
        "protocol": "udp",
        "compression": False,
        "chunking": False
    }

    with patch("outputs.graylog.socket.socket") as mock_socket:
        sock = mock_socket.return_value.__enter__.return_value

        send_to_graylog(event, config)

        sock.sendto.assert_called_once()

        packet, destination = sock.sendto.call_args.args

        assert destination == ("localhost", 12201)
        assert b'"version": "1.1"' in packet
        assert len(packet) <= 1400

