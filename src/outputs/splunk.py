import json
import os
import ssl
import urllib.request

SPLUNK_HEC_URL = os.environ.get(
    "SPLUNK_HEC_URL",
    "https://192.168.0.191:8088/services/collector/event"
)

def send_to_splunk(ocsf_event):
    token = os.environ.get("SPLUNK_HEC_TOKEN")

    if not token:
        raise ValueError("SPLUNK_HEC_TOKEN is not configured")

    payload = {
        "source": "SecBridge",
        "sourcetype": "_json",
        "event": ocsf_event
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        SPLUNK_HEC_URL,
        data=data,
        headers={
            "Authorization": f"Splunk {token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    context = ssl._create_unverified_context()  # Local lab only

    with urllib.request.urlopen(
        request, context=context, timeout=10
    ) as response:
        result = json.loads(response.read())

        if result.get("code") != 0:
            raise RuntimeError(f"Splunk rejected event: {result}")

        print("SecBridge: Event sent to Splunk")
