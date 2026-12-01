
import json
import os
import ssl
import urllib.request


def send_to_splunk(ocsf_event, config):
    """Forward an OCSF event to Splunk HEC."""

    url = config["url"].rstrip("/")

    if not url.endswith("/services/collector/event"):
        url += "/services/collector/event"

    token_env = config.get("token_env", "SPLUNK_HEC_TOKEN")
    token = os.environ.get(token_env)

    if not token:
        raise ValueError(
            f"Splunk token environment variable "
            f"{token_env} is not configured"
        )

    payload = {
        "source": "SecBridge",
        "sourcetype": "_json",
        "event": ocsf_event
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Splunk {token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    # Verify HTTPS certificates by default.
    # Only disable verification for a trusted local lab.
    if config.get("verify_ssl", True):
        context = ssl.create_default_context()
    else:
        context = ssl._create_unverified_context()

    with urllib.request.urlopen(
        request,
        context=context,
        timeout=10
    ) as response:
        result = json.loads(response.read())

        if result.get("code") != 0:
            raise RuntimeError(
                f"Splunk rejected event: {result}"
            )

        print("SecBridge: Event forwarded to Splunk")
