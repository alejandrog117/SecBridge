
from pathlib import Path
import yaml

# Find the SecBridge project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Configuration files
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "config.yaml"
EXAMPLE_CONFIG = PROJECT_ROOT / "config" / "config.example.yaml"


def load_config(config_path=None):
    """Load and validate the SecBridge configuration."""

    if config_path:
        path = Path(config_path).expanduser()
    elif DEFAULT_CONFIG.is_file():
        path = DEFAULT_CONFIG
    else:
        path = EXAMPLE_CONFIG

    if not path.is_file():
        raise FileNotFoundError(
            f"SecBridge configuration not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(
            "SecBridge configuration must be a YAML mapping."
        )

    # Validate required configuration sections
    for section in ("inputs", "storage", "outputs"):
        if section not in config or not isinstance(config[section], dict):
            raise ValueError(
                f"Missing or invalid configuration section: {section}"
            )

    # Validate optional routing configuration
    if "routing" in config:
        if not isinstance(config["routing"], dict):
            raise ValueError(
                "Invalid configuration section: routing"
            )

    return config

def resolve_path(path):
    """Resolve relative paths from the project root."""

    path = Path(path).expanduser()

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path.resolve()
