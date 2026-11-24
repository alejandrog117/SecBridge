
import json
import time


def read_suricata(log_path):
    """Read new Suricata events from the configured log file."""

    print(f"SecBridge: Monitoring Suricata logs at {log_path}")

    with open(log_path, "r", encoding="utf-8") as log:
        # Start at the end so we only receive NEW events
        log.seek(0, 2)

        while True:
            line = log.readline()

            if not line:
                time.sleep(0.5)
                continue

            try:
                event = json.loads(line)

                if event.get("event_type") in ("flow", "alert", "dns"):
                    yield event

            except json.JSONDecodeError:
                print("SecBridge: Skipped invalid JSON line")
