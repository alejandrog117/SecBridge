import gzip
import json
import os
import socket


# GELF UDP limits
MAX_PACKET_SIZE = 1400
CHUNK_HEADER_SIZE = 12
MAX_CHUNKS = 128
CHUNK_MAGIC = b"\x1e\x0f"


# OCSF severity to GELF severity
SEVERITY_MAP = {
    0: 6,   # Unknown
    1: 6,   # Informational
    2: 5,   # Low
    3: 4,   # Medium
    4: 3,   # High
    5: 2,   # Critical
    6: 0,   # Fatal
    99: 6   # Other
}


def build_gelf_message(ocsf_event):
    """Convert an OCSF event into a GELF message."""

    payload = {
        "version": "1.1",
        "host": "SecBridge",
        "short_message": ocsf_event.get(
            "class_name", "OCSF Event"
        ),
        "full_message": json.dumps(ocsf_event),
        "level": SEVERITY_MAP.get(
            ocsf_event.get("severity_id", 0), 6
        ),
        "_class_uid": ocsf_event.get("class_uid", 0),
        "_category_uid": ocsf_event.get("category_uid", 0),
        "_type_uid": ocsf_event.get("type_uid", 0),
        "_severity_id": ocsf_event.get("severity_id", 0)
    }

    # Convert OCSF milliseconds to GELF seconds.
    if "time" in ocsf_event:
        payload["timestamp"] = ocsf_event["time"] / 1000

    return json.dumps(payload).encode("utf-8")


def chunk_message(message):
    """Split a large message into GELF UDP chunks."""

    if len(message) <= MAX_PACKET_SIZE:
        return [message]

    chunk_size = MAX_PACKET_SIZE - CHUNK_HEADER_SIZE

    chunks = [
        message[i:i + chunk_size]
        for i in range(0, len(message), chunk_size)
    ]

    if len(chunks) > MAX_CHUNKS:
        raise ValueError(
            "Graylog message exceeds maximum GELF chunk count"
        )

    message_id = os.urandom(8)
    total_chunks = len(chunks)

    packets = []

    for sequence, chunk in enumerate(chunks):

        header = (
            CHUNK_MAGIC
            + message_id
            + bytes([sequence, total_chunks])
        )

        packets.append(header + chunk)

    return packets


def send_to_graylog(ocsf_event, config):
    """Forward an OCSF event to Graylog using GELF UDP."""

    host = config.get("host", "localhost")
    port = int(config.get("port", 12201))
    protocol = config.get("protocol", "udp").lower()

    if protocol != "udp":
        raise ValueError("Unsupported Graylog protocol")

    if not 1 <= port <= 65535:
        raise ValueError("Invalid Graylog port")

    message = build_gelf_message(ocsf_event)

    # Compress the message before chunking.
    if config.get("compression", True):
        message = gzip.compress(message)

    # Split large messages when chunking is enabled.
    if config.get("chunking", True):
        packets = chunk_message(message)
    else:
        if len(message) > MAX_PACKET_SIZE:
            raise ValueError(
                "Graylog message exceeds packet size "
                "and chunking is disabled"
            )

        packets = [message]

    # Send all packets to Graylog.
    with socket.socket(
        socket.AF_INET, socket.SOCK_DGRAM
    ) as sock:

        for packet in packets:
            sock.sendto(packet, (host, port))

    print("SecBridge: Event sent to Graylog via UDP.")
