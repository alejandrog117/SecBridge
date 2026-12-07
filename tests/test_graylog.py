import gzip
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from outputs.graylog import (
    build_gelf_message,
    chunk_message,
    send_to_graylog,
    MAX_PACKET_SIZE,
    CHUNK_HEADER_SIZE,
    MAX_CHUNKS,
    CHUNK_MAGIC
)


@pytest.fixture
def event():
    return {
        "class_uid": 4001,
        "class_name": "Network Activity",
        "category_uid": 4,
        "type_uid": 400106,
        "severity_id": 1,
        "time": 1760000000000,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Suricata"
            }
        }
    }


def test_gelf_format(event):
    payload = json.loads(build_gelf_message(event))

    assert payload["version"] == "1.1"
    assert payload["host"] == "SecBridge"
    assert payload["short_message"] == "Network Activity"
    assert payload["_class_uid"] == 4001
    assert payload["_category_uid"] == 4
    assert payload["_type_uid"] == 400106


def test_original_event_preserved(event):
    payload = json.loads(build_gelf_message(event))

    assert json.loads(payload["full_message"]) == event


@pytest.mark.parametrize(
    "severity, expected",
    [
        (0, 6),
        (1, 6),
        (2, 5),
        (3, 4),
        (4, 3),
        (5, 2),
        (6, 0),
        (99, 6)
    ]
)
def test_severity_mapping(event, severity, expected):
    event["severity_id"] = severity

    payload = json.loads(build_gelf_message(event))

    assert payload["level"] == expected
    assert payload["_severity_id"] == severity


def test_timestamp_conversion(event):
    payload = json.loads(build_gelf_message(event))

    assert payload["timestamp"] == event["time"] / 1000


def test_small_message():
    message = b"Small GELF message"

    packets = chunk_message(message)

    assert packets == [message]


def test_chunk_headers():
    message = b"A" * 5000

    packets = chunk_message(message)

    assert len(packets) == 4

    message_id = packets[0][2:10]

    for sequence, packet in enumerate(packets):
        assert packet[:2] == CHUNK_MAGIC
        assert packet[2:10] == message_id
        assert packet[10] == sequence
        assert packet[11] == len(packets)
        assert len(packet) <= MAX_PACKET_SIZE


def test_chunk_reassembly():
    message = b"SecBridge test event" * 500

    packets = chunk_message(message)

    reconstructed = b"".join(
        packet[CHUNK_HEADER_SIZE:]
        for packet in packets
    )

    assert reconstructed == message


def test_maximum_chunk_count():
    chunk_size = MAX_PACKET_SIZE - CHUNK_HEADER_SIZE

    message = b"A" * (chunk_size * MAX_CHUNKS)

    packets = chunk_message(message)

    assert len(packets) == MAX_CHUNKS


def test_oversized_message():
    chunk_size = MAX_PACKET_SIZE - CHUNK_HEADER_SIZE

    message = b"A" * (chunk_size * MAX_CHUNKS + 1)

    with pytest.raises(ValueError):
        chunk_message(message)


def test_udp_forwarding(event):
    config = {
        "host": "localhost",
        "port": 12201,
        "protocol": "udp",
        "compression": False,
        "chunking": True
    }

    with patch("outputs.graylog.socket.socket") as mock:
        sock = mock.return_value.__enter__.return_value

        send_to_graylog(event, config)

        sock.sendto.assert_called_once_with(
            build_gelf_message(event),
            ("localhost", 12201)
        )


def test_compression(event):
    config = {
        "compression": True,
        "chunking": True
    }

    with patch("outputs.graylog.socket.socket") as mock:
        sock = mock.return_value.__enter__.return_value

        send_to_graylog(event, config)

        packet = sock.sendto.call_args.args[0]

        assert packet[:2] == b"\x1f\x8b"
        assert gzip.decompress(packet) == build_gelf_message(event)


def test_compressed_chunked_forwarding(event):
    import random

    event["raw_data"] = random.Random(42).randbytes(
        10000
    ).hex()

    config = {
        "compression": True,
        "chunking": True
    }

    with patch("outputs.graylog.socket.socket") as mock:
        sock = mock.return_value.__enter__.return_value

        send_to_graylog(event, config)

        packets = [
            call.args[0]
            for call in sock.sendto.call_args_list
        ]

        assert len(packets) > 1
        assert all(
            len(packet) <= MAX_PACKET_SIZE
            for packet in packets
        )

        reconstructed = b"".join(
            packet[CHUNK_HEADER_SIZE:]
            for packet in packets
        )

        assert gzip.decompress(
            reconstructed
        ) == build_gelf_message(event)


def test_chunking_disabled(event):
    event["raw_data"] = "A" * 5000

    config = {
        "compression": False,
        "chunking": False
    }

    with pytest.raises(ValueError):
        send_to_graylog(event, config)


def test_unsupported_protocol(event):
    with pytest.raises(ValueError):
        send_to_graylog(event, {"protocol": "tcp"})


def test_invalid_port(event):
    with pytest.raises(ValueError):
        send_to_graylog(event, {"port": 70000})


def test_forwarding_error(event):
    with patch("outputs.graylog.socket.socket") as mock:
        sock = mock.return_value.__enter__.return_value

        sock.sendto.side_effect = OSError("Network error")

        with pytest.raises(OSError):
            send_to_graylog(event, {})
