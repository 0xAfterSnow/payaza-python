"""Tests for the vIBAN Customer API."""

import json

import responses as rsps

PATH = "/live/payaza-account/api/v1/mainaccounts/merchant/customer"

CUSTOMER = dict(
    customer_reference="customer_account_001",
    type="individual",
    email="johndoe@company.com",
    phone="+2348012345679",
    country_code="NG",
    address={
        "street": "123 Main Street",
        "city": "Lagos",
        "subdivision": "Lagos",
        "postal_code": "100001",
        "country_code": "NG",
    },
    individual={"first_name": "John", "last_name": "Doe", "date_of_birth": "1990-01-15"},
    identifications=[{"type": "PASSPORT", "number": "A12345678", "issuing_country": "NG"}],
    documents=[{"type": "IDENTITY_DOCUMENT", "side": "FRONT", "url": "https://example.com/id.png"}],
    account=["USD"],
)


@rsps.activate
def test_create_customer(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{PATH}",
        json={"success": True, "data": {"id": "cus_1", "status": "UNDER_REVIEW"}},
        status=200,
    )

    resp = client.customers.create_or_update(**CUSTOMER, idempotency_key="john-doe-001-create-1")

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["customer_reference"] == "customer_account_001"
    assert body["individual"]["first_name"] == "John"
    assert body["account"] == ["USD"]
    assert "business" not in body
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers["Idempotency-Key"] == "john-doe-001-create-1"
    assert resp["data"]["status"] == "UNDER_REVIEW"


@rsps.activate
def test_create_customer_generates_idempotency_key(client, base_url):
    rsps.add(rsps.POST, f"{base_url}{PATH}", json={"success": True}, status=200)
    rsps.add(rsps.POST, f"{base_url}{PATH}", json={"success": True}, status=200)

    client.customers.create_or_update(**CUSTOMER)
    client.customers.create_or_update(**CUSTOMER)

    k1 = rsps.calls[0].request.headers["Idempotency-Key"]
    k2 = rsps.calls[1].request.headers["Idempotency-Key"]
    assert k1 and k2 and k1 != k2


@rsps.activate
def test_get_customer(client, base_url):
    rsps.add(rsps.GET, f"{base_url}{PATH}", json={"success": True, "data": {}}, status=200)

    client.customers.get("customer_account_001")

    sent = rsps.calls[0].request
    assert "operation=GET" in sent.url
    assert "customer_reference=customer_account_001" in sent.url
    assert sent.headers["X-TenantID"] == "test"
    assert "Idempotency-Key" not in sent.headers


@rsps.activate
def test_list_customers(client, base_url):
    rsps.add(rsps.GET, f"{base_url}{PATH}", json={"success": True, "data": []}, status=200)

    client.customers.list(page_number=0, page_size=20)

    url = rsps.calls[0].request.url
    assert "operation=LIST" in url and "page_number=0" in url and "page_size=20" in url


@rsps.activate
def test_live_client_sends_live_tenant(base_url):
    from payaza import Payaza

    rsps.add(rsps.GET, f"{base_url}{PATH}", json={"success": True}, status=200)
    Payaza(api_key="k").customers.list()
    assert rsps.calls[0].request.headers["X-TenantID"] == "live"


import pytest


@pytest.mark.parametrize("ref", ["account_001", "x" * 65, "has space in it!!", "bad/char/reference_1"])
def test_invalid_customer_reference_rejected(client, ref):
    with pytest.raises(ValueError, match="customer_reference"):
        client.customers.create_or_update(**{**CUSTOMER, "customer_reference": ref})
    with pytest.raises(ValueError, match="customer_reference"):
        client.customers.get(ref)
