"""Tests for Transaction Reporting preferences."""

import json

import pytest
import responses as rsps

PATH = "/live/merchant-settings/report-preferences"


@rsps.activate
def test_get_report_preferences(client, base_url):
    rsps.add(rsps.GET, f"{base_url}{PATH}", json={"success": True, "data": {"frequency": "MONTHLY"}}, status=200)

    resp = client.report_preferences.get()

    assert rsps.calls[0].request.headers["is_encrypted"] == "false"
    assert resp["data"]["frequency"] == "MONTHLY"


@rsps.activate
def test_set_report_preferences(client, base_url):
    rsps.add(rsps.POST, f"{base_url}{PATH}", json={"success": True}, status=200)

    client.report_preferences.set(
        include_collections=True,
        include_payouts=False,
        frequency="WEEKLY",
        file_format="XLSX",
        recipients=["ops@example.com"],
        enabled=True,
        is_encrypted=True,
    )

    sent = rsps.calls[0].request
    assert sent.headers["is_encrypted"] == "true"
    assert json.loads(sent.body) == {
        "include_collections": True,
        "include_payouts": False,
        "frequency": "WEEKLY",
        "file_format": "XLSX",
        "recipients": ["ops@example.com"],
        "enabled": True,
    }


@rsps.activate
def test_set_sends_only_given_fields(client, base_url):
    rsps.add(rsps.POST, f"{base_url}{PATH}", json={"success": True}, status=200)
    client.report_preferences.set(enabled=False)
    assert json.loads(rsps.calls[0].request.body) == {"enabled": False}


def test_set_rejects_bad_frequency(client):
    with pytest.raises(ValueError, match="frequency"):
        client.report_preferences.set(frequency="HOURLY")


def test_set_rejects_bad_file_format(client):
    with pytest.raises(ValueError, match="file_format"):
        client.report_preferences.set(file_format="PDF")
