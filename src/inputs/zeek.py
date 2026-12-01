import json
import time

from pathlib import Path
from inputs.log_reader import LogReader


ZEEK_LOGS = {
    "conn.log": "conn",
    "dns.log": "dns",
    "http.log": "http"
}


def read_zeek(log_path, stop_event=None):
    """Read new Zeek events from the configured log directory."""

    log_directory = Path(log_path)

    readers = {
        filename: LogReader(log_directory / filename)
        for filename in ZEEK_LOGS
    }


    try:
        while stop_event is None or not stop_event.is_set():
            received_data = False

            for filename, event_type in ZEEK_LOGS.items():

                if stop_event is not None and stop_event.is_set():
                    break

                line = readers[filename].read_line()

                if line is None:
                    continue

                received_data = True

                try:
                    event = json.loads(line)

                    if isinstance(event, dict):
                        event["event_type"] = event_type
                        yield event

                except json.JSONDecodeError:
                    print(
                        f"SecBridge: Skipped invalid JSON in {filename}"
                    )

            if not received_data:
                time.sleep(0.1)

    finally:
        for reader in readers.values():
            reader.close()
