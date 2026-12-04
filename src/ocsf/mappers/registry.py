from ocsf.mappers.suricata.flow import map_suricata_flow
from ocsf.mappers.suricata.alert import map_suricata_alert
from ocsf.mappers.suricata.dns import map_suricata_dns

from ocsf.mappers.zeek.conn import map_zeek_conn
from ocsf.mappers.zeek.dns import map_zeek_dns
from ocsf.mappers.zeek.http import map_zeek_http

from ocsf.mappers.syslog.authentication import map_syslog_authentication
from ocsf.mappers.syslog.system import map_syslog_system
from ocsf.mappers.syslog.sudo import map_syslog_sudo


# Registry of supported OCSF mappers
MAPPERS = {
    "suricata": {
        "flow": map_suricata_flow,
        "alert": map_suricata_alert,
        "dns": map_suricata_dns,
    },
    "zeek": {
        "conn": map_zeek_conn,
        "dns": map_zeek_dns,
        "http": map_zeek_http,
    },
    "syslog": {
        "authentication": map_syslog_authentication,
        "system": map_syslog_system,
        "sudo": map_syslog_sudo,
    },
}


def normalize_event(source, event):
    """Normalize an input event into OCSF."""

    event_type = event.get("event_type")

    mapper = MAPPERS.get(source, {}).get(event_type)

    if mapper is None:
        raise ValueError(
            f"Unsupported event: {source}/{event_type}"
        )

    return mapper(event)
