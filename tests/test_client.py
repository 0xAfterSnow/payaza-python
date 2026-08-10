"""
Tests for the core Payaza client — init, auth headers, error handling.
"""
import base64
import json

import pytest
import responses as rsps

from payaza import Payaza, PayazaAPIError, PayazaAuthError, PayazaNetworkError


def test_requires_api_key():
    with pytest.raises(ValueError):
        Payaza(api_key="")


def test_live_base_url():
    c = Payaza(api_key="key")
    assert c.base_url == "https://api.payaza.africa"


def test_resources_are_attached(client):
    assert hasattr(client, "collections")
    assert hasattr(client, "virtual_accounts")
    assert hasattr(client, "payouts")
    assert hasattr(client, "accounts")
    assert hasattr(client, "transactions")
    assert hasattr(client, "misc")
    assert hasattr(client, "momo_collections")
    assert hasattr(client, "refunds")
    assert hasattr(client, "auth_capture")
    assert hasattr(client, "sub_accounts")
    assert hasattr(client, "split_settlements")
    assert hasattr(client, "eur_accounts")
    assert hasattr(client, "branches")
    assert hasattr(client, "subscriptions")


def test_authorization_header_is_base64_payaza_prefix(client):
    expected = base64.b64encode(b"test_key_abc123").decode()
    headers = client._default_headers()
    assert headers["Authorization"] == f"Payaza {expected}"
    assert "X-TenantID" not in headers
    assert "X-ProductID" not in headers


def test_tenant_id_from_sandbox_flag():
    assert Payaza(api_key="k", sandbox=True).tenant_id == "test"
    assert Payaza(api_key="k", sandbox=False).tenant_id == "live"


def test_tenant_headers_only_tenant_id(client):
    headers = client.tenant_headers()
    assert headers == {"X-TenantID": "test"}
    assert "X-ProductID" not in headers


def test_product_headers_for_momo_apis(client):
    headers = client.product_headers()
    assert headers == {"X-TenantID": "test", "X-ProductID": "app"}


@rsps.activate
def test_get_merges_extra_headers(client, base_url):
    rsps.add(rsps.GET, f"{base_url}/live/example", json={"ok": True}, status=200)

    client.get("/live/example", headers=client.tenant_headers())

    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers["Authorization"].startswith("Payaza ")


@rsps.activate
def test_patch_method(client, base_url):
    rsps.add(rsps.PATCH, f"{base_url}/live/example", json={"ok": True}, status=200)

    resp = client.patch("/live/example", {"status": "paused"})

    sent = rsps.calls[0].request
    assert json.loads(sent.body) == {"status": "paused"}
    assert resp["ok"] is True


@rsps.activate
def test_auth_error_raises(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/example",
        json={"message": "Authentication failed", "status": False},
        status=401,
    )
    with pytest.raises(PayazaAuthError):
        client.get("/live/example")


@rsps.activate
def test_api_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/example",
        json={"message": "Bad request"},
        status=400,
    )
    with pytest.raises(PayazaAPIError) as excinfo:
        client.post("/live/example", {})
    assert excinfo.value.status_code == 400
