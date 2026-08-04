"""Tests for MoMo / XOF / ZAR / SLE collections."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError


# --------------------------------------------------
# Process Collection
# --------------------------------------------------

@rsps.activate
def test_process_collection_momo_kes(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-collection",
        json={
            "response_code": "09",
            "response_message": "PENDING",
            "transaction_reference": "UDHJQ012340",
            "requires_otp": False,
        },
        status=200,
    )

    resp = client.momo_collections.process_collection(
        amount=200.27,
        customer_number="233123456789",
        transaction_reference="UDHJQ012340",
        transaction_description="Test Payment",
        customer_bank_code="SAFKEN",
        currency_code="KES",
        customer_email="bigmaitre@blondmail.com",
        customer_first_name="Robert",
        customer_last_name="Stones",
        customer_phone_number="012345678901",
        country_code="KE",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["currency_code"] == "KES"
    assert body["customer_bank_code"] == "SAFKEN"
    assert body["customer_number"] == "233123456789"
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers["X-ProductID"] == "app"
    assert resp["response_code"] == "09"


@rsps.activate
def test_process_collection_xof_with_redirect(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-collection",
        json={
            "response_code": "09",
            "response_message": "PENDING",
            "transaction_reference": "MOCIV0009383",
            "requires_otp": True,
            "otp_length": 4,
            "payment_token": "45c3d124-7831-4f97-8844-581bf497a20b",
            "payee": "+2251114462945",
            "payment_method": "ORANGE_CI",
            "transaction_channel": "MOMCIV",
        },
        status=200,
    )

    resp = client.momo_collections.process_collection(
        amount=350,
        customer_number="2251114462945",
        transaction_reference="MOCIV0009383",
        customer_bank_code="MOMCIV",
        currency_code="XOF",
        customer_phone_number="2251114462945",
        country_code="CI",
        redirect_url="https://example.com/callback",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["redirect_url"] == "https://example.com/callback"
    assert resp["requires_otp"] is True
    assert resp["payment_token"] is not None


@rsps.activate
def test_process_collection_zar_capitec(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-collection",
        json={
            "response_code": "09",
            "response_message": "PENDING",
            "transaction_reference": "testpayment",
            "redirect_customer_to_url_processing": True,
            "payment_completion_url": "https://pay.example/zar",
        },
        status=200,
    )

    resp = client.momo_collections.process_collection(
        amount=10,
        transaction_reference="testpayment",
        transaction_description="Test Payment",
        customer_bank_code="CPZZAR",
        currency_code="ZAR",
        customer_email="johndoe@gmail.com",
        customer_first_name="john",
        customer_last_name="Doe",
        redirect_url="https://www.zar.com/",
        id_number="940109044508210",
        customer_phone_number="08166750025",
        country_code="ZA",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert "customer_number" not in body
    assert body["id_number"] == "940109044508210"
    assert body["customer_bank_code"] == "CPZZAR"
    assert resp["redirect_customer_to_url_processing"] is True


@rsps.activate
def test_process_collection_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-collection",
        json={"message": "Invalid bank code"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.momo_collections.process_collection(
            amount=100,
            transaction_reference="bad",
            customer_bank_code="XXX",
            currency_code="KES",
            customer_phone_number="1",
            country_code="KE",
            customer_number="233123456789",
        )


# --------------------------------------------------
# Transaction Status
# --------------------------------------------------

@rsps.activate
def test_get_transaction_status(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/subsidiary/collections/v1/check-status",
        json={
            "response_code": "00",
            "transaction_reference": "UDH012345",
            "transaction_amount": 200.27,
            "transaction_status": "Completed",
            "currency": "GHS",
        },
        status=200,
    )

    resp = client.momo_collections.get_transaction_status(
        transaction_reference="UDH012345",
        country_code="GH",
    )

    sent = rsps.calls[0].request
    assert "transaction_reference=UDH012345" in sent.url
    assert "country_code=GH" in sent.url
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers["X-ProductID"] == "app"
    assert resp["transaction_status"] == "Completed"


@rsps.activate
def test_get_transaction_status_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/subsidiary/collections/v1/check-status",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.momo_collections.get_transaction_status(
            transaction_reference="missing",
            country_code="KE",
        )


# --------------------------------------------------
# XOF Process OTP
# --------------------------------------------------

@rsps.activate
def test_process_otp(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-otp",
        json={
            "response_code": "09",
            "response_message": "PENDING",
            "redirect_customer_to_url_processing": False,
        },
        status=200,
    )

    resp = client.momo_collections.process_otp(
        payment_token="45c3d124-7831-4f97-8844-581bf497a20b",
        otp_code="4567",
        payee="+2251114462945",
        payment_method="ORANGE_CI",
        transaction_reference="MOCIV0009383",
        transaction_channel="MOMCIV",
        country_code="CI",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["otp_code"] == "4567"
    assert body["payment_method"] == "ORANGE_CI"
    assert sent.headers["X-ProductID"] == "app"
    assert resp["response_message"] == "PENDING"


@rsps.activate
def test_process_otp_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/collections/v1/process-otp",
        json={"message": "Invalid OTP"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.momo_collections.process_otp(
            payment_token="bad",
            otp_code="0000",
            payee="+225",
            payment_method="ORANGE_CI",
            transaction_reference="x",
            transaction_channel="MOMCIV",
            country_code="CI",
        )


# --------------------------------------------------
# Test Account Funding
# --------------------------------------------------

@rsps.activate
def test_fund_test_collection(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/funding/v1/process-collection",
        json={
            "response_code": "00",
            "response_message": "Account Successfully Funded",
        },
        status=200,
    )

    resp = client.momo_collections.fund_test_collection(
        transaction_reference="MOCIV0009384",
        country_code="CI",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body == {
        "transaction_reference": "MOCIV0009384",
        "country_code": "CI",
    }
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers["X-ProductID"] == "app"
    assert resp["response_code"] == "00"


@rsps.activate
def test_fund_test_collection_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/subsidiary/funding/v1/process-collection",
        json={"message": "Invalid reference"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.momo_collections.fund_test_collection(
            transaction_reference="bad",
            country_code="KE",
        )
