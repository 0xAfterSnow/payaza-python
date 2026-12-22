"""Tests for Payment Links."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError

BASE = "/live/payment-link/merchant"


@rsps.activate
def test_create_payment_link(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/create-payment-link",
        json={"success": True, "data": {"id": 42, "payment_link_name": "TechMeetup2027"}},
        status=200,
    )

    resp = client.payment_links.create(
        payment_link_name="TechMeetup2027",
        has_fixed_amount=True,
        payment_amount=500,
        country_code="NGA",
        currency_code="NGN",
        fee_bearer_type="Customer",
        collect_customer_email=True,
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body == {
        "payment_link_name": "TechMeetup2027",
        "has_fixed_amount": True,
        "payment_amount": 500,
        "country_code": "NGA",
        "currency_code": "NGN",
        "fee_bearer_type": "Customer",
        "collect_customer_email": True,
    }
    assert "X-TenantID" not in sent.headers
    assert resp["data"]["id"] == 42


def test_create_fixed_amount_requires_payment_amount(client):
    with pytest.raises(ValueError, match="payment_amount"):
        client.payment_links.create(
            payment_link_name="X",
            has_fixed_amount=True,
            country_code="NGA",
            currency_code="NGN",
            fee_bearer_type="Customer",
        )


def test_create_rejects_bad_fee_bearer(client):
    with pytest.raises(ValueError, match="fee_bearer_type"):
        client.payment_links.create(
            payment_link_name="X",
            has_fixed_amount=False,
            country_code="NGA",
            currency_code="NGN",
            fee_bearer_type="Merchant",
        )


@rsps.activate
def test_create_payment_link_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/create-payment-link",
        json={"message": "custom_url already taken"},
        status=400,
    )
    with pytest.raises(PayazaAPIError):
        client.payment_links.create(
            payment_link_name="X",
            has_fixed_amount=False,
            country_code="NGA",
            currency_code="NGN",
            fee_bearer_type="Business",
        )


@rsps.activate
def test_update_payment_link_sends_only_given_fields(client, base_url):
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/update-payment-link",
        json={"success": True},
        status=200,
    )

    client.payment_links.update(42, success_message="Thanks!", has_fixed_amount=False)

    sent = rsps.calls[0].request
    assert "link_id=42" in sent.url
    assert sent.method == "PATCH"
    assert json.loads(sent.body) == {"success_message": "Thanks!", "has_fixed_amount": False}


@pytest.mark.parametrize("method,endpoint", [("activate", "activate"), ("deactivate", "deactivate")])
@rsps.activate
def test_activate_deactivate(client, base_url, method, endpoint):
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/{endpoint}-payment-link",
        json={"success": True},
        status=200,
    )

    resp = getattr(client.payment_links, method)(7)

    sent = rsps.calls[0].request
    assert sent.method == "PATCH"
    assert "link_id=7" in sent.url
    assert resp["success"] is True


@rsps.activate
def test_list_payment_links(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/fetch-payment-links",
        json={"success": True, "data": {"content": []}},
        status=200,
    )

    client.payment_links.list(page=1, size=10, search="meetup")

    url = rsps.calls[0].request.url
    assert "page=1" in url and "size=10" in url and "search=meetup" in url


@rsps.activate
def test_list_payment_link_transactions(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/fetch-payment-link-transactions",
        json={"success": True, "data": []},
        status=200,
    )

    client.payment_links.list_transactions(42, page=2)

    url = rsps.calls[0].request.url
    assert "link_id=42" in url and "page=2" in url
