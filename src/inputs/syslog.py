import re
import time

from inputs.log_reader import LogReader


SYSLOG_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"(?P<hostname>\S+)\s+"
    r"(?P<application>[^\s:\[]+)"
    r"(?:\[(?P<pid>\d+)\])?"
    r"(?::\s*|\s+)"
    r"(?P<message>.*)$"
)

def classify_syslog(event):
    application = event["application"].lower()
    message = event["message"].lower()

    # SSH authentication
    if application in ("sshd", "sshd-session", "sshd-auth"):
        if "accepted password" in message or "accepted publickey" in message:
            return "authentication"

        if "failed password" in message or "authentication failure" in message:
            return "authentication"

    # PAM authentication and session activity
    if "pam_unix" in message:
        if any(keyword in message for keyword in (
            "session opened",
            "session closed",
            "authentication failure"
        )):
            return "authentication"

    # Sudo command activity
    if application == "sudo" and "command=" in message:
        return "sudo"

    # General system activity
    return "system"

def parse_syslog(line):
    match = SYSLOG_PATTERN.match(line.strip())

    if not match:
        return None

    event = match.groupdict()

    if event["pid"] is not None:
        event["pid"] = int(event["pid"])

    event["raw_data"] = line.strip()
    event["event_type"] = classify_syslog(event)

    return event


def read_syslog(path, stop_event=None):
    reader = LogReader(path)

    try:
        while stop_event is None or not stop_event.is_set():
            line = reader.read_line()

            if not line:
                time.sleep(0.5)
                continue

            event = parse_syslog(line)

            if event is not None:
                yield event

    finally:
        reader.close()
