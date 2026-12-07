import json 
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocsf.mappers.suricata.flow import map_suricata_flow
from ocsf.mappers.suricata.alert import map_suricata_alert
from ocsf.mappers.suricata.dns import map_suricata_dns
from ocsf.validator import validate_ocsf_event


def generate_events():
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S.%f%z"
    )

    common = {
        "timestamp": timestamp,
        "src_ip": "192.0.2.10",
        "dest_ip": "198.51.100.20",
        "src_port": 50000,
        "dest_port": 53,
        "proto": "UDP",
    }

    flow = {
        **common,
        "event_type": "flow",
        "flow_id": 1001,
        "flow": {
            "pkts_toserver": 3,
            "pkts_toclient": 2,
            "bytes_toserver": 200,
            "bytes_toclient": 400,
        },
    }

    alert = {
        **common,
        "event_type": "alert",
        "flow_id": 1002,
        "alert": {
            "action": "allowed",
            "gid": 1,
            "signature_id": 2022973,
            "rev": 1,
            "signature": "SecBridge Simulated Test Alert",
            "category": "Misc activity",
            "severity": 1,
        },
    }

    dns = {
        **common,
        "event_type": "dns",
        "flow_id": 1003,
        "dns": {
            "version": 3,
            "type": "request",
            "tx_id": 1,
            "id": 1234,
            "queries": [
                {
                    "rrname": "example.com",
                    "rrtype": "A",
                }
            ],
        },
    }

    return [
        ("Flow", flow, map_suricata_flow, 4001),
        ("Alert", alert, map_suricata_alert, 2004),
        ("DNS", dns, map_suricata_dns, 4003),
    ]


def main():
    print("SecBridge: Generating simulated Suricata events...\n")
    passed = 0

    for name, event, mapper, expected_class in generate_events():
        try:
            converted = mapper(event)

            print(f"\n{'=' * 50}")
            print(f"Testing Suricata {name} Event")
            print(f"{'=' * 50}")

            print("\n[1] Original Suricata Event:")
            print(json.dumps(event, indent=4))

            print("\n[2] Converted OCSF Event:")
            print(json.dumps(converted, indent=4))

            print("\n[3] Validation Result:")

            valid = (
                converted.get("class_uid") == expected_class
                and validate_ocsf_event(converted)
            )

            if valid:
                print(f"PASS: {name}\n")
                passed += 1
            else:
                print(f"FAIL: {name}\n")

        except Exception as error:
            print(f"FAIL: {name} - {error}\n")

    print(f"SecBridge Test Results: {passed}/3 passed")
    return 0 if passed == 3 else 1


def test_suricata_flow():
    name, event, mapper, expected_class = generate_events()[0]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert validate_ocsf_event(converted)


def test_suricata_alert():
    name, event, mapper, expected_class = generate_events()[1]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert validate_ocsf_event(converted)


def test_suricata_dns():
    name, event, mapper, expected_class = generate_events()[2]

    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert validate_ocsf_event(converted)

def test_suricata_dns_legacy_query():
    event = generate_events()[2][1]

    event["dns"] = {
        "version": 2,
        "type": "query",
        "id": 1234,
        "rrname": "example.com",
        "rrtype": "A"
    }

    converted = map_suricata_dns(event)

    assert converted["class_uid"] == 4003
    assert converted["activity_id"] == 1
    assert converted["query"]["hostname"] == "example.com"
    assert converted["query"]["type"] == "A"
    assert validate_ocsf_event(converted)


def test_suricata_dns_legacy_answer():
    event = generate_events()[2][1]

    event["dns"] = {
        "version": 2,
        "type": "answer",
        "id": 1234,
        "rrname": "example.com",
        "rrtype": "A",
        "rcode": "NOERROR"
    }

    converted = map_suricata_dns(event)

    assert converted["class_uid"] == 4003
    assert converted["activity_id"] == 2
    assert converted["query"]["hostname"] == "example.com"
    assert converted["query"]["type"] == "A"
    assert validate_ocsf_event(converted)


def test_suricata_dns_missing_hostname():
    event = generate_events()[2][1]

    event["dns"] = {
        "version": 2,
        "type": "answer",
        "id": 1234,
        "rrtype": "A"
    }

    converted = map_suricata_dns(event)

    assert converted["class_uid"] == 4003
    assert "query" not in converted
    assert validate_ocsf_event(converted)



if __name__ == "__main__":
    sys.exit(main())
