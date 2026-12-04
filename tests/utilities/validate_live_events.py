import argparse
import json
import subprocess
import sys
import tempfile

from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ocsf.mappers.suricata.flow import map_suricata_flow
from ocsf.mappers.suricata.alert import map_suricata_alert
from ocsf.mappers.suricata.dns import map_suricata_dns


OCSF_DIR = PROJECT_ROOT / "ocsf"

SCHEMA_PATH = OCSF_DIR / "ocsf-schema-1.7.0.json"

TOOLKIT_PATH = (
    OCSF_DIR
    / "toolkit"
    / "ocsf-toolkit_v0.9.0_linux_amd64"
    / "ocsf-toolkit"
)

MAPPERS = {
    "flow": map_suricata_flow,
    "alert": map_suricata_alert,
    "dns": map_suricata_dns
}


def main():
    parser = argparse.ArgumentParser(
        description="Validate real Suricata events against OCSF"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Maximum events to validate per event type"
    )

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    if not SCHEMA_PATH.is_file():
        parser.error("OCSF schema not found. Run setup_ocsf.sh.")

    if not TOOLKIT_PATH.is_file():
        parser.error("OCSF Toolkit not found. Run setup_ocsf.sh.")

    tested = Counter()
    passed = Counter()
    failed = Counter()

    malformed = 0

    with tempfile.TemporaryDirectory() as temp_dir:

        event_file = Path(temp_dir) / "event.json"

        for line in sys.stdin:

            try:
                event = json.loads(line)
            except ValueError:
                malformed += 1
                continue

            event_type = event.get("event_type")

            if event_type not in MAPPERS:
                continue

            if tested[event_type] >= args.limit:
                continue

            tested[event_type] += 1

            try:
                normalized = MAPPERS[event_type](event)

                event_file.write_text(
                    json.dumps(normalized),
                    encoding="utf-8"
                )

                result = subprocess.run(
                    [
                        str(TOOLKIT_PATH),
                        "--schema", str(SCHEMA_PATH),
                        "--event", str(event_file),
                        "--validate",
                        "--fail-on-validation-errors",
                        "--report-output", "-"
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60
                )

                if result.returncode == 0:
                    passed[event_type] += 1
                else:
                    failed[event_type] += 1

                    print(f"\nFAILED: {event_type}")
                    print(result.stdout)
                    print(result.stderr)

            except Exception as error:
                failed[event_type] += 1
                print(f"\nERROR: {event_type}: {error}")

    print("\n==================================")
    print("SecBridge OCSF Validation Summary")
    print("==================================")

    for event_type in MAPPERS:
        print(f"\nEvent type: {event_type}")
        print(f"Tested: {tested[event_type]}")
        print(f"Passed: {passed[event_type]}")
        print(f"Failed: {failed[event_type]}")

    total_tested = sum(tested.values())
    total_passed = sum(passed.values())
    total_failed = sum(failed.values())

    print("\n==================================")
    print(f"Total tested: {total_tested}")
    print(f"Total passed: {total_passed}")
    print(f"Total failed: {total_failed}")
    print(f"Malformed JSON skipped: {malformed}")

    if total_tested:
        rate = total_passed / total_tested * 100
        print(f"Pass rate: {rate:.2f}%")

    print("==================================")

    if total_failed or any(tested[t] == 0 for t in MAPPERS):
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
