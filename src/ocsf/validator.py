import json
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OCSF_DIR = PROJECT_ROOT / "ocsf"

SCHEMA_PATH = OCSF_DIR / "ocsf-schema-1.7.0.json"

TOOLKIT_PATH = (
    OCSF_DIR
    / "toolkit"
    / "ocsf-toolkit_v0.9.0_linux_amd64"
    / "ocsf-toolkit"
)


def check_ocsf_dependencies():
    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(
            f"OCSF schema not found: {SCHEMA_PATH}"
        )

    if not TOOLKIT_PATH.is_file():
        raise FileNotFoundError(
            f"OCSF Toolkit not found: {TOOLKIT_PATH}"
        )


def validate_ocsf_event(event):
    try:
        check_ocsf_dependencies()

        result = subprocess.run(
            [
                str(TOOLKIT_PATH),
                "--schema", str(SCHEMA_PATH),
                "--event", "-",
                "--validate",
                "--fail-on-validation-errors",
                "--report-output", "-"
            ],
            input=json.dumps(event),
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode != 0:
            print("SecBridge: OCSF validation failed.")
            print(result.stdout)
            print(result.stderr)
            return False

        return True

    except Exception as error:
        print(f"SecBridge: OCSF validation error: {error}")
        return False
