from ocsf.mappers.suricata.flow import map_suricata_flow
from ocsf.mappers.suricata.alert import map_suricata_alert
from ocsf.mappers.suricata.dns import map_suricata_dns

from ocsf.mappers.zeek.conn import map_zeek_conn
from ocsf.mappers.zeek.dns import map_zeek_dns
from ocsf.mappers.zeek.http import map_zeek_http


# Registry of supported OCSF mappers
MAPPERS = {
    "suricata": {
        "flow": map_suricata_flow,
        "alert": map_suricata_alert,
        "dns": map_suricata_dns
    },
    "zeek": {
        "conn": map_zeek_conn,
        "dns": map_zeek_dns,
        "http": map_zeek_http
    }
}


def normalize_event(source, event):
    """Select the appropriate mapper and normalize an event."""

    event_type = event.get("event_type")

    mapper = MAPPERS.get(source, {}).get(event_type)

    if mapper is None:
        raise ValueError(
            f"Unsupported event: {source}/{event_type}"
        )

    return mapper(event)
