import json
import ssl
import sys
import pytest
import urllib.error

from pathlib import Path
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from outputs.splunk import send_to_splunk


def sample_event():
    return {
        "class_uid": 4001,
        "category_uid": 4,
        "activity_id": 1,
        "type_uid": 400101,
        "severity_id": 1,
        "time": 1796385600000,
        "metadata": {
            "version": "1.7.0",
            "product": {
                "name": "Suricata"
            }
        }
    }


@pytest.fixture
def splunk_config(monkeypatch):
    monkeypatch.setenv(
        "SPLUNK_HEC_TOKEN",
        "test-token"
    )

    return {
        "url": "https://localhost:8088",
        "token_env": "SPLUNK_HEC_TOKEN",
        "verify_ssl": True
    }


@pytest.fixture
def mock_splunk():
    with patch(
        "outputs.splunk.urllib.request.urlopen"
    ) as mock_urlopen:

        response = MagicMock()
        response.read.return_value = json.dumps({
            "text": "Success",
            "code": 0
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        yield mock_urlopen, response


def test_splunk_endpoint(splunk_config, mock_splunk):
    mock_urlopen, _ = mock_splunk

    send_to_splunk(sample_event(), splunk_config)

    request = mock_urlopen.call_args.args[0]

    assert request.full_url == (
        "https://localhost:8088/services/collector/event"
    )


def test_splunk_existing_endpoint(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    splunk_config["url"] = (
        "https://localhost:8088/services/collector/event/"
    )

    send_to_splunk(sample_event(), splunk_config)

    request = mock_urlopen.call_args.args[0]

    assert request.full_url == (
        "https://localhost:8088/services/collector/event"
    )


def test_splunk_authentication(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    send_to_splunk(sample_event(), splunk_config)

    request = mock_urlopen.call_args.args[0]

    assert request.get_header("Authorization") == (
        "Splunk test-token"
    )


def test_splunk_missing_token(
    splunk_config, monkeypatch, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    monkeypatch.delenv(
        "SPLUNK_HEC_TOKEN",
        raising=False
    )

    with pytest.raises(ValueError, match="not configured"):
        send_to_splunk(sample_event(), splunk_config)

    mock_urlopen.assert_not_called()


def test_splunk_custom_token(
    splunk_config, monkeypatch, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    monkeypatch.setenv(
        "CUSTOM_SPLUNK_TOKEN",
        "custom-test-token"
    )

    splunk_config["token_env"] = "CUSTOM_SPLUNK_TOKEN"

    send_to_splunk(sample_event(), splunk_config)

    request = mock_urlopen.call_args.args[0]

    assert request.get_header("Authorization") == (
        "Splunk custom-test-token"
    )


def test_splunk_payload(splunk_config, mock_splunk):
    mock_urlopen, _ = mock_splunk
    event = sample_event()

    send_to_splunk(event, splunk_config)

    request = mock_urlopen.call_args.args[0]
    payload = json.loads(request.data)

    assert payload["source"] == "SecBridge"
    assert payload["sourcetype"] == "_json"
    assert payload["event"] == event


def test_splunk_request_method(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    send_to_splunk(sample_event(), splunk_config)

    request = mock_urlopen.call_args.args[0]

    assert request.get_method() == "POST"
    assert request.get_header("Content-type") == (
        "application/json"
    )


def test_splunk_ssl_enabled(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    # Verify that certificate checking is enabled by default.
    splunk_config.pop("verify_ssl")

    send_to_splunk(sample_event(), splunk_config)

    context = mock_urlopen.call_args.kwargs["context"]

    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True


def test_splunk_ssl_disabled(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    splunk_config["verify_ssl"] = False

    send_to_splunk(sample_event(), splunk_config)

    context = mock_urlopen.call_args.kwargs["context"]

    assert context.verify_mode == ssl.CERT_NONE
    assert context.check_hostname is False


def test_splunk_success(
    splunk_config, mock_splunk, capsys
):
    mock_urlopen, _ = mock_splunk

    send_to_splunk(sample_event(), splunk_config)

    mock_urlopen.assert_called_once()

    output = capsys.readouterr().out

    assert "Event forwarded to Splunk" in output


def test_splunk_rejected_event(
    splunk_config, mock_splunk
):
    _, response = mock_splunk

    response.read.return_value = json.dumps({
        "text": "Invalid data format",
        "code": 6
    }).encode("utf-8")

    with pytest.raises(RuntimeError, match="Splunk rejected"):
        send_to_splunk(sample_event(), splunk_config)


def test_splunk_connection_error(
    splunk_config, mock_splunk
):
    mock_urlopen, _ = mock_splunk

    mock_urlopen.side_effect = urllib.error.URLError(
        "Connection refused"
    )

    with pytest.raises(urllib.error.URLError):
        send_to_splunk(sample_event(), splunk_config)


def test_splunk_timeout(splunk_config, mock_splunk):
    mock_urlopen, _ = mock_splunk

    send_to_splunk(sample_event(), splunk_config)

    assert mock_urlopen.call_args.kwargs["timeout"] == 10
