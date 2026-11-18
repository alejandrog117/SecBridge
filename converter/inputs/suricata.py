import json
import time

SURICATA_LOG = "/var/log/suricata/eve.json"

def read_suricata():
    print("SecBridge: Waiting for Suricata events...")

    with open(SURICATA_LOG, "r") as log:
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
                print("Skipped invalid JSON line")



