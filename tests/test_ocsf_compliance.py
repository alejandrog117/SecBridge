import json
import os
import subprocess
from pathlib import Path

import pytest

from test_secbridge import generate_events
from test_zeek import generate_zeek_events
from test_syslog import generate_syslog_events

PROJECT_ROOT = Path(__file__).resolve().parents[1]

OCSF_DIR = PROJECT_ROOT / "ocsf"

SCHEMA_PATH = Path(
    os.environ.get(
        "OCSF_SCHEMA_PATH",
        str(OCSF_DIR / "ocsf-schema-1.7.0.json")
    )
).expanduser()

TOOLKIT_PATH = (
    OCSF_DIR
    / "toolkit"
    / "ocsf-toolkit_v0.9.0_linux_amd64"
    / "ocsf-toolkit"
)



@pytest.mark.parametrize(
    "name,event,mapper,expected_class",
    generate_events()
    + generate_zeek_events()
    + generate_syslog_events(),
    ids=[
        "suricata-flow",
        "suricata-alert",
        "suricata-dns",
        "zeek-conn",
        "zeek-dns",
        "zeek-http",
        "syslog-ssh-password-success",
        "syslog-ssh-publickey-success",
        "syslog-ssh-password-failure",
        "syslog-ssh-invalid-user",
        "syslog-pam-session-opened",
        "syslog-pam-session-closed",
        "syslog-pam-authentication-failure",
        "syslog-sudo-command",
        "syslog-system-event",
        "syslog-remote-event"
    ]
)


def test_ocsf_compliance(
    name, event, mapper, expected_class, tmp_path
):
    assert TOOLKIT_PATH.is_file(), (
        f"OCSF Toolkit not found: {TOOLKIT_PATH}"
    )

    assert os.access(TOOLKIT_PATH, os.X_OK), (
        f"OCSF Toolkit is not executable: {TOOLKIT_PATH}"
    )

    assert SCHEMA_PATH.is_file(), (
        f"OCSF schema not found: {SCHEMA_PATH}"
    )

    normalized_event = mapper(event)

    assert normalized_event["class_uid"] == expected_class

    event_file = tmp_path / "event.json"

    event_file.write_text(
        json.dumps(normalized_event, indent=4),
        encoding="utf-8"
    )

    result = subprocess.run(
        [
            str(TOOLKIT_PATH),
            "--schema", str(SCHEMA_PATH),
            "--event", str(event_file),
            "--validate",
            "--fail-on-validation-errors",
            "--report-output", "-",
            "--pretty-json"
        ],
        capture_output=True,
        text=True,
        timeout=60
    )

    assert result.returncode == 0, (
        f"{name} failed OCSF validation:\n"
        f"{result.stdout}\n{result.stderr}"
    )
