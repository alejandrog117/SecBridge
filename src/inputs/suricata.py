import json
import time

from inputs.log_reader import LogReader


def read_suricata(log_path, stop_event=None):
    """Read new Suricata events from the configured log file."""

    reader = LogReader(log_path)

    try:
        while stop_event is None or not stop_event.is_set():
            line = reader.read_line()

            if line is None:
                time.sleep(0.1)
                continue

            try:
                event = json.loads(line)

                if isinstance(event, dict):
                    if event.get("event_type") in ("flow", "alert", "dns"):
                        yield event

            except json.JSONDecodeError:
                print("SecBridge: Skipped invalid Suricata JSON")

    finally:
        reader.close()
