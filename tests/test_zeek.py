import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocsf.mappers.zeek.conn import map_zeek_conn
from ocsf.mappers.zeek.dns import map_zeek_dns
from ocsf.mappers.zeek.http import map_zeek_http
from ocsf.validator import validate_ocsf_event


def generate_zeek_events():
    """Generate simulated Zeek events for testing."""

    common = {
        "ts": 1796161901.459118,
        "id.orig_h": "192.0.2.10",
        "id.orig_p": 50000,
        "id.resp_h": "198.51.100.20",
        "id.resp_p": 80
    }

    conn = {
        **common,
        "uid": "TEST-CONN-001",
        "event_type": "conn",
        "proto": "tcp",
        "duration": 1.5,
        "conn_state": "SF",
        "orig_pkts": 5,
        "resp_pkts": 4,
        "orig_ip_bytes": 300,
        "resp_ip_bytes": 600
    }

    dns = {
        **common,
        "uid": "TEST-DNS-001",
        "event_type": "dns",
        "id.resp_p": 53,
        "proto": "udp",
        "query": "example.com",
        "qtype_name": "A",
        "rcode": 0,
        "rcode_name": "NOERROR",
        "answers": ["198.51.100.20"],
        "TTLs": [60.0]
    }

    http = {
        **common,
        "uid": "TEST-HTTP-001",
        "event_type": "http",
        "method": "GET",
        "host": "example.com",
        "uri": "/",
        "version": "1.1",
        "request_body_len": 0,
        "response_body_len": 577,
        "status_code": 200,
        "status_msg": "OK"
    }

    return [
        ("Zeek Connection", conn, map_zeek_conn, 4001),
        ("Zeek DNS", dns, map_zeek_dns, 4003),
        ("Zeek HTTP", http, map_zeek_http, 4002)
    ]


def test_zeek_conn():
    name, event, mapper, expected_class = generate_zeek_events()[0]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert converted["metadata"]["product"]["name"] == "Zeek"
    assert converted["src_endpoint"]["ip"] == event["id.orig_h"]
    assert converted["dst_endpoint"]["ip"] == event["id.resp_h"]
    assert converted["connection_info"]["protocol_name"] == "tcp"
    assert validate_ocsf_event(converted)


def test_zeek_dns():
    name, event, mapper, expected_class = generate_zeek_events()[1]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert converted["metadata"]["product"]["name"] == "Zeek"
    assert converted["query"]["hostname"] == "example.com"
    assert converted["dst_endpoint"]["port"] == 53
    assert validate_ocsf_event(converted)


def test_zeek_http():
    name, event, mapper, expected_class = generate_zeek_events()[2]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert converted["metadata"]["product"]["name"] == "Zeek"
    assert converted["activity_id"] == 3
    assert converted["http_request"]["http_method"] == "GET"
    assert converted["http_response"]["code"] == 200
    assert validate_ocsf_event(converted)


def test_zeek_http_missing_method():
    event = generate_zeek_events()[2][1].copy()

    event.pop("method")
    event.pop("host")
    event.pop("uri")

    converted = map_zeek_http(event)

    assert converted["class_uid"] == 4002
    assert converted["activity_id"] == 0
    assert converted["http_response"]["code"] == 200
    assert validate_ocsf_event(converted)

def test_zeek_dns_missing_hostname():
    event = generate_zeek_events()[1][1].copy()

    event.pop("query")
    event.pop("qtype_name")

    converted = map_zeek_dns(event)

    assert converted["class_uid"] == 4003
    assert "query" not in converted
    assert validate_ocsf_event(converted)


def test_zeek_dns_type_without_hostname():
    event = generate_zeek_events()[1][1].copy()

    event.pop("query")

    converted = map_zeek_dns(event)

    assert converted["class_uid"] == 4003
    assert "query" not in converted
    assert validate_ocsf_event(converted)
