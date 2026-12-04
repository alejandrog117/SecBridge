
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from inputs.syslog import parse_syslog
from ocsf.mappers.syslog.authentication import map_syslog_authentication
from ocsf.mappers.syslog.sudo import map_syslog_sudo
from ocsf.mappers.syslog.system import map_syslog_system
from ocsf.validator import validate_ocsf_event


TIMESTAMP = "2026-12-03T14:40:47.787139-05:00"


def generate_syslog_events():
    """Generate simulated Syslog events for testing."""

    samples = [
        (
            "SSH Successful Password",
            f"{TIMESTAMP} ubuntu1 sshd[1001]: "
            "Accepted password for testuser from 192.0.2.10 port 50000 ssh2",
            map_syslog_authentication,
            3002
        ),
        (
            "SSH Successful Public Key",
            f"{TIMESTAMP} ubuntu1 sshd[1002]: "
            "Accepted publickey for testuser from 192.0.2.10 port 50001 ssh2",
            map_syslog_authentication,
            3002
        ),
        (
            "SSH Failed Password",
            f"{TIMESTAMP} ubuntu1 sshd[1003]: "
            "Failed password for testuser from 192.0.2.10 port 50002 ssh2",
            map_syslog_authentication,
            3002
        ),
        (
            "SSH Invalid User",
            f"{TIMESTAMP} ubuntu1 sshd[1004]: "
            "Failed password for invalid user unknown "
            "from 192.0.2.10 port 50003 ssh2",
            map_syslog_authentication,
            3002
        ),
        (
            "PAM Session Opened",
            f"{TIMESTAMP} ubuntu1 sshd-session[1005]: "
            "pam_unix(sshd:session): session opened "
            "for user testuser(uid=1000) by (uid=0)",
            map_syslog_authentication,
            3002
        ),
        (
            "PAM Session Closed",
            f"{TIMESTAMP} ubuntu1 sshd-session[1006]: "
            "pam_unix(sshd:session): session closed for user testuser",
            map_syslog_authentication,
            3002
        ),
        (
            "PAM Authentication Failure",
            f"{TIMESTAMP} ubuntu1 sshd-auth[1007]: "
            "pam_unix(sshd:auth): authentication failure; "
            "rhost=192.0.2.10 user=testuser",
            map_syslog_authentication,
            3002
        ),
        (
            "Sudo Command",
            f"{TIMESTAMP} ubuntu1 sudo[1008]: "
            "testuser : TTY=pts/0 ; PWD=/home/testuser ; "
            "USER=root ; COMMAND=/usr/bin/ls -l",
            map_syslog_sudo,
            0
        ),
        (
            "System Event",
            f"{TIMESTAMP} ubuntu1 systemd[1]: "
            "Started System Logging Service.",
            map_syslog_system,
            0
        ),
        (
            "Remote Syslog Event",
            f"{TIMESTAMP} kali secbridge_test "
            "Authorized client final security verification",
            map_syslog_system,
            0
        )
    ]

    events = []

    for name, line, mapper, expected_class in samples:
        event = parse_syslog(line)

        assert event is not None

        events.append(
            (name, event, mapper, expected_class)
        )

    return events


@pytest.mark.parametrize(
    "name,event,mapper,expected_class",
    generate_syslog_events(),
    ids=[
        "ssh-password-success",
        "ssh-publickey-success",
        "ssh-password-failure",
        "ssh-invalid-user",
        "pam-session-opened",
        "pam-session-closed",
        "pam-authentication-failure",
        "sudo-command",
        "system-event",
        "remote-syslog"
    ]
)
def test_syslog_ocsf_mapping(name, event, mapper, expected_class):
    converted = mapper(event)

    assert converted["class_uid"] == expected_class
    assert converted["metadata"]["product"]["name"] == "Syslog"
    assert converted["metadata"]["version"] == "1.7.0"
    assert converted["raw_data"] == event["raw_data"]
    assert converted["message"] == event["message"]
    assert validate_ocsf_event(converted)


def test_syslog_ssh_success():
    _, event, mapper, _ = generate_syslog_events()[0]

    converted = mapper(event)

    assert event["event_type"] == "authentication"
    assert converted["activity_id"] == 1
    assert converted["status_id"] == 1
    assert converted["user"]["name"] == "testuser"
    assert converted["src_endpoint"]["ip"] == "192.0.2.10"
    assert converted["src_endpoint"]["port"] == 50000
    assert converted["dst_endpoint"]["hostname"] == "ubuntu1"
    assert converted["is_remote"] is True


def test_syslog_ssh_publickey():
    _, event, mapper, _ = generate_syslog_events()[1]

    converted = mapper(event)

    assert event["event_type"] == "authentication"
    assert converted["activity_id"] == 1
    assert converted["status_id"] == 1


def test_syslog_ssh_failure():
    _, event, mapper, _ = generate_syslog_events()[2]

    converted = mapper(event)

    assert event["event_type"] == "authentication"
    assert converted["activity_id"] == 1
    assert converted["status_id"] == 2
    assert converted["user"]["name"] == "testuser"


def test_syslog_invalid_user():
    _, event, mapper, _ = generate_syslog_events()[3]

    converted = mapper(event)

    assert converted["status_id"] == 2
    assert converted["user"]["name"] == "unknown"


def test_syslog_pam_session_opened():
    _, event, mapper, _ = generate_syslog_events()[4]

    converted = mapper(event)

    assert event["event_type"] == "authentication"
    assert converted["activity_id"] == 1
    assert converted["status_id"] == 1
    assert converted["user"]["name"] == "testuser"


def test_syslog_pam_session_closed():
    _, event, mapper, _ = generate_syslog_events()[5]

    converted = mapper(event)

    assert converted["activity_id"] == 2
    assert converted["type_uid"] == 300202
    assert converted["status_id"] == 1
    assert converted["user"]["name"] == "testuser"


def test_syslog_pam_authentication_failure():
    _, event, mapper, _ = generate_syslog_events()[6]

    converted = mapper(event)

    assert converted["activity_id"] == 1
    assert converted["status_id"] == 2
    assert converted["user"]["name"] == "testuser"


def test_syslog_sudo():
    _, event, mapper, _ = generate_syslog_events()[7]

    converted = mapper(event)
    details = converted["unmapped"]

    assert event["event_type"] == "sudo"
    assert converted["activity_id"] == 99
    assert details["requesting_user"] == "testuser"
    assert details["target_user"] == "root"
    assert details["terminal"] == "pts/0"
    assert details["working_directory"] == "/home/testuser"
    assert details["command"] == "/usr/bin/ls -l"
    assert details["pid"] == 1008


def test_syslog_system():
    _, event, mapper, _ = generate_syslog_events()[8]

    converted = mapper(event)

    assert event["event_type"] == "system"
    assert converted["activity_id"] == 0
    assert converted["unmapped"]["hostname"] == "ubuntu1"
    assert converted["unmapped"]["application"] == "systemd"
    assert converted["unmapped"]["pid"] == 1


def test_syslog_remote():
    _, event, mapper, _ = generate_syslog_events()[9]

    converted = mapper(event)

    assert event["hostname"] == "kali"
    assert event["application"] == "secbridge_test"
    assert event["pid"] is None
    assert event["event_type"] == "system"
    assert converted["unmapped"]["hostname"] == "kali"
    assert "pid" not in converted["unmapped"]


def test_syslog_timestamp():
    _, event, mapper, _ = generate_syslog_events()[0]

    converted = mapper(event)

    assert converted["time"] == 1796326847787


def test_syslog_parser_with_pid():
    line = (
        f"{TIMESTAMP} ubuntu1 systemd[123]: Test message"
    )

    event = parse_syslog(line)

    assert event["timestamp"] == TIMESTAMP
    assert event["hostname"] == "ubuntu1"
    assert event["application"] == "systemd"
    assert event["pid"] == 123
    assert event["message"] == "Test message"
    assert event["raw_data"] == line


def test_syslog_parser_without_pid():
    line = f"{TIMESTAMP} ubuntu1 logger: Test message"

    event = parse_syslog(line)

    assert event["pid"] is None
    assert event["application"] == "logger"
    assert event["message"] == "Test message"


@pytest.mark.parametrize("line", [
    "",
    "invalid",
    "invalid log"
])
def test_syslog_invalid_format(line):
    assert parse_syslog(line) is None
