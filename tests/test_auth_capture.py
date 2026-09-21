"""Tests for Auth / Capture / Void."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError


# --------------------------------------------------
# Authorize
# --------------------------------------------------

@rsps.activate
def test_authorize_with_card(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/authorize",
        json={
            "authorization_reference": "AUTH-1234567890",
            "status": "AUTHORIZED",
            "authorization_code": "123456",
            "authorized_amount": 100,
            "currency": "NGN",
            "message": "Authorization successful",
            "do3dsAuth": False,
        },
        status=200,
    )

    resp = client.auth_capture.authorize(
        authorization_reference="AUTH-1234567890",
        amount=100,
        currency="NGN",
        card_number="5123456789012346",
        card_expiry_month="12",
        card_expiry_year="2025",
        card_cvv="123",
        customer_email="customer@example.com",
        customer_name="John Doe",
        order_reference="ORD-001",
        merchant_reference="MR-001",
        expire_in_days=7,
        authorization_webhook_url="https://example.com/webhook",
        authorization_redirect_url="https://merchant-site.com/checkout/complete",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["authorization_reference"] == "AUTH-1234567890"
    assert body["card_number"] == "5123456789012346"
    assert body["expire_in_days"] == 7
    assert "card_token" not in body
    assert sent.headers.get("X-TenantID") in (None, "")
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["status"] == "AUTHORIZED"


@rsps.activate
def test_authorize_with_token_and_3ds(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/authorize",
        json={
            "authorization_reference": "AUTH-3DS",
            "status": "PENDING",
            "message": "3DS Authentication Required",
            "do3dsAuth": True,
            "threeDsHtml": "<html>...</html>",
        },
        status=200,
    )

    resp = client.auth_capture.authorize(
        authorization_reference="AUTH-3DS",
        amount=50,
        currency="NGN",
        card_token="token_reference_here",
        customer_email="a@b.com",
        customer_name="Jane",
        authorization_redirect_url="https://merchant-site.com/checkout/complete",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["card_token"] == "token_reference_here"
    assert "card_number" not in body
    assert resp["do3dsAuth"] is True


@rsps.activate
def test_authorize_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/authorize",
        json={"status": "DECLINED", "message": "Card declined"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.auth_capture.authorize(
            authorization_reference="AUTH-BAD",
            amount=1,
            currency="NGN",
            customer_email="a@b.com",
            customer_name="X",
            authorization_redirect_url="https://merchant-site.com/checkout/complete",
            card_number="4111111111111111",
            card_expiry_month="01",
            card_expiry_year="2030",
            card_cvv="100",
        )


# --------------------------------------------------
# Capture
# --------------------------------------------------

@rsps.activate
def test_capture_success(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/capture",
        json={
            "authorization_reference": "AUTH-1234567890",
            "status": "AUTHORIZED",
            "authorized_amount": 100,
            "message": "Authorization successful",
        },
        status=200,
    )

    resp = client.auth_capture.capture(
        authorization_reference="AUTH-1234567890",
        capture_reference="CAP-001",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body == {
        "authorization_reference": "AUTH-1234567890",
        "capture_reference": "CAP-001",
    }
    assert resp["authorization_reference"] == "AUTH-1234567890"


@rsps.activate
def test_capture_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/capture",
        json={
            "status": "ERROR",
            "message": "Authorization has expired",
            "error_code": "AUTH_EXPIRED",
        },
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.auth_capture.capture(
            authorization_reference="AUTH-EXPIRED",
            capture_reference="CAP-X",
        )


# --------------------------------------------------
# Void
# --------------------------------------------------

@rsps.activate
def test_void_success(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/void",
        json={
            "void_reference": "VOID-1705123456-WXYZ5678",
            "status": "VOIDED",
            "voided_amount": 100,
            "remaining_amount": 0,
            "message": "Void successful",
        },
        status=200,
    )

    resp = client.auth_capture.void(
        authorization_reference="AUTH-ABCD1234EFGH5678IJKL",
        void_reference="VOID-001",
        void_reason="Customer cancellation",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["void_reason"] == "Customer cancellation"
    assert resp["status"] == "VOIDED"


@rsps.activate
def test_void_without_reason(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/void",
        json={"status": "VOIDED", "message": "Void successful"},
        status=200,
    )

    client.auth_capture.void(
        authorization_reference="AUTH-1",
        void_reference="VOID-1",
    )
    body = json.loads(rsps.calls[0].request.body)
    assert "void_reason" not in body


@rsps.activate
def test_void_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/card/auth_capture/void",
        json={
            "status": "ERROR",
            "message": "A captured authorization cannot be voided.",
        },
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.auth_capture.void(
            authorization_reference="AUTH-CAP",
            void_reference="VOID-X",
        )


# --------------------------------------------------
# Get single
# --------------------------------------------------

@rsps.activate
def test_get_authorization(client, base_url):
    ref = "AUTH-1234567890"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/card/auth_capture/authorize/{ref}",
        json={
            "status": "AUTHORIZED",
            "authorization_reference": ref,
            "authorization_amount": 100,
            "captured_amount": 0,
            "remaining_amount": 100,
            "currency": "NGN",
            "card_last_4": "2346",
            "card_brand": "MASTERCARD",
        },
        status=200,
    )

    resp = client.auth_capture.get_authorization(ref)
    assert resp["remaining_amount"] == 100
    assert resp["card_last_4"] == "2346"
    assert rsps.calls[0].request.headers.get("X-TenantID") in (None, "")


@rsps.activate
def test_get_authorization_not_found(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/card/auth_capture/authorize/missing",
        json={"status": "ERROR", "message": "Authorization not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.auth_capture.get_authorization("missing")


# --------------------------------------------------
# List
# --------------------------------------------------

@rsps.activate
def test_list_authorizations(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/card/auth_capture/authorize",
        json={
            "authorizations": [
                {
                    "authorization_reference": "AUTH-1234567890",
                    "status": "AUTHORIZED",
                    "authorization_amount": 100,
                }
            ],
            "page": 0,
            "size": 20,
            "total_elements": 1,
            "total_pages": 1,
            "has_next": False,
            "has_previous": False,
        },
        status=200,
    )

    resp = client.auth_capture.list_authorizations(
        status="AUTHORIZED",
        page=0,
        size=20,
        from_date="2025-01-01 00:00:00",
        to_date="2025-01-31 23:59:59",
    )

    sent = rsps.calls[0].request
    assert "status=AUTHORIZED" in sent.url
    assert "page=0" in sent.url
    assert "size=20" in sent.url
    assert "from_date=" in sent.url
    assert resp["total_elements"] == 1
    assert len(resp["authorizations"]) == 1


@rsps.activate
def test_list_authorizations_no_filters(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/card/auth_capture/authorize",
        json={"authorizations": [], "total_elements": 0},
        status=200,
    )

    resp = client.auth_capture.list_authorizations()
    assert resp["authorizations"] == []
