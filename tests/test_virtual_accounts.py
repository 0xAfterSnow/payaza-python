"""Tests for the Virtual Accounts resource."""

import json

import responses as rsps
import pytest
from payaza import PayazaAPIError


# --------------------------------------------------
# Create Dynamic Virtual Account
# --------------------------------------------------

@rsps.activate
def test_create_dynamic_virtual_account(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={
            "status": "success",
            "account_number": "1234567890",
            "bank_name": "78 FINANCE COMPANY LIMITED",
            "account_name": "John Doe",
            "account_reference": "VA-123abc",
        },
        status=200,
    )

    resp = client.virtual_accounts.create_dynamic_virtual_account(
        account_name="John Doe",
        account_type="Dynamic",
        bank_code="1067",
        account_reference="VA-123abc",
        customer_first_name="John",
        customer_last_name="Doe",
        customer_email="john@example.com",
        customer_phone_number="08012345678",
        transaction_amount=5000.00,
        bvn="12345678901",
        has_amount_validation=True,
        transaction_description="Test payment",
        expires_in_minutes=45,
    )

    # Verify the request payload (optional)
    sent = rsps.calls[0].request
    import json
    body = json.loads(sent.body)
    assert body["account_name"] == "John Doe"
    assert body["bank_code"] == "1067"
    assert body["bvn"] == "12345678901"
    assert body["transaction_amount"] == "5000"
    assert body["has_amount_validation"] == "true"
    assert body["expires_in_minutes"] == "45"

    assert resp["status"] == "success"
    assert resp["account_number"] == "1234567890"


@rsps.activate
def test_create_dynamic_virtual_account_minimal(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={
            "status": "success",
            "account_number": "0987654321",
            "bank_name": "FIDELITY BANK LIMITED",
            "account_name": "Jane Doe",
            "account_reference": "VA-456def",
        },
        status=200,
    )

    resp = client.virtual_accounts.create_dynamic_virtual_account(
        account_name="Jane Doe",
        bank_code="117",
        account_reference="VA-456def",
        customer_first_name="Jane",
        customer_last_name="Doe",
        customer_email="jane@example.com",
        customer_phone_number="08087654321",
        transaction_amount=2500.00,
    )

    sent = rsps.calls[0].request
    import json
    body = json.loads(sent.body)
    assert body["account_type"] == "Dynamic"  # default
    assert body["transaction_amount"] == "2500"
    assert "bvn" not in body
    assert "has_amount_validation" not in body
    assert "expires_in_minutes" not in body

    assert resp["status"] == "success"
    assert resp["account_number"] == "0987654321"


@rsps.activate
def test_create_dynamic_virtual_account_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={"message": "Invalid bank code"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.virtual_accounts.create_dynamic_virtual_account(
            account_name="Error Test",
            bank_code="999",
            account_reference="VA-999",
            customer_first_name="Error",
            customer_last_name="Test",
            customer_email="error@example.com",
            customer_phone_number="08000000000",
            transaction_amount=100.00,
        )


# --------------------------------------------------
# Create Static Virtual Account
# --------------------------------------------------

@rsps.activate
def test_create_static_virtual_account(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={
            "status": "success",
            "account_number": "1122334455",
            "bank_name": "78 FINANCE COMPANY LIMITED",
            "account_name": "John Doe Static",
            "account_reference": "STATIC-123abc",
        },
        status=200,
    )

    resp = client.virtual_accounts.create_static_virtual_account(
        account_name="John Doe Static",
        bank_code="1067",
        bvn="12345678901",
        bvn_validated=True,
        account_reference="STATIC-123abc",
        customer_first_name="John",
        customer_last_name="Doe",
        customer_email="john@example.com",
        customer_phone_number="08012345678",
    )

    # Verify the request payload
    sent = rsps.calls[0].request
    import json
    body = json.loads(sent.body)
    assert body["account_type"] == "Static"  # default
    assert body["bvn"] == "12345678901"
    assert body["bvn_validated"] is True
    assert body["account_reference"] == "STATIC-123abc"
    assert "transaction_amount" not in body  # static accounts don't have amount

    assert resp["status"] == "success"
    assert resp["account_number"] == "1122334455"


@rsps.activate
def test_create_static_virtual_account_minimal(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={
            "status": "success",
            "account_number": "9988776655",
            "bank_name": "FIDELITY BANK LIMITED",
            "account_name": "Jane Doe Static",
            "account_reference": "STATIC-456def",
        },
        status=200,
    )

    resp = client.virtual_accounts.create_static_virtual_account(
        account_name="Jane Doe Static",
        bank_code="117",
        bvn="98765432109",
        bvn_validated=False,
        account_reference="STATIC-456def",
        customer_first_name="Jane",
        customer_last_name="Doe",
        customer_email="jane@example.com",
        customer_phone_number="08087654321",
    )

    sent = rsps.calls[0].request
    import json
    body = json.loads(sent.body)
    assert body["bvn_validated"] is False

    assert resp["status"] == "success"
    assert resp["account_number"] == "9988776655"


@rsps.activate
def test_create_static_virtual_account_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
        json={"message": "BVN already in use"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.virtual_accounts.create_static_virtual_account(
            account_name="Error Test",
            bank_code="1067",
            bvn="00000000000",
            bvn_validated=True,
            account_reference="STATIC-999",
            customer_first_name="Error",
            customer_last_name="Test",
            customer_email="error@example.com",
            customer_phone_number="08000000000",
        )

# --------------------------------------------------
# Get Virtual Account Status
# --------------------------------------------------

@rsps.activate
def test_get_virtual_account_status(client, base_url):
    account_number = "7000009201"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/detail/virtual_account/{account_number}",
        json={
            "status": "success",
            "account_number": account_number,
            "account_name": "John Doe Static",
            "bank_name": "78 FINANCE COMPANY LIMITED",
            "balance": 5000.00,
            "is_active": True,
            "created_at": "2025-01-15T10:30:00Z",
        },
        status=200,
    )

    resp = client.virtual_accounts.get_virtual_account_status(account_number)

    assert resp["status"] == "success"
    assert resp["account_number"] == account_number
    assert resp["is_active"] is True


@rsps.activate
def test_get_virtual_account_status_not_found(client, base_url):
    account_number = "9999999999"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/detail/virtual_account/{account_number}",
        json={"message": "Virtual account not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError) as excinfo:
        client.virtual_accounts.get_virtual_account_status(account_number)

    assert excinfo.value.status_code == 404
    assert excinfo.value.response["message"] == "Virtual account not found"


# --------------------------------------------------
# VA Transaction Status (by transaction reference)
# --------------------------------------------------

@rsps.activate
def test_get_transaction_status_initialized(client, base_url):
    ref = "Ref1234567890"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/transfer_notification_controller/transaction-query",
        json={
            "message": "Transaction data found",
            "success": True,
            "data": {
                "transaction_reference": ref,
                "amount_received": 1000,
                "transaction_status": "Initialized",
                "currency": "NGN",
                "transaction_type": "VirtualAccount",
                "virtual_account_number": "7000009348",
                "status_reason": "Awaiting customer to complete payment",
            },
        },
        status=200,
    )

    resp = client.virtual_accounts.get_transaction_status(ref)

    sent = rsps.calls[0].request
    assert "transaction_reference=Ref1234567890" in sent.url
    # Virtual Accounts: X-TenantID not required
    assert sent.headers.get("X-TenantID") in (None, "")
    assert resp["success"] is True
    assert resp["data"]["transaction_status"] == "Initialized"


@rsps.activate
def test_get_transaction_status_completed(client, base_url):
    ref = "Ref1234567890"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/transfer_notification_controller/transaction-query",
        json={
            "message": "Transaction data found",
            "success": True,
            "data": {
                "transaction_reference": ref,
                "transaction_status": "Completed",
                "sender_name": "Jill Stones",
                "status_reason": "Transfer Successful",
            },
        },
        status=200,
    )

    resp = client.virtual_accounts.get_transaction_status(ref)
    assert resp["data"]["transaction_status"] == "Completed"


@rsps.activate
def test_get_transaction_status_error_raises(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/transfer_notification_controller/transaction-query",
        json={"message": "Transaction not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.virtual_accounts.get_transaction_status("missing-ref")


# --------------------------------------------------
# VA / Collection status by merchant reference
# --------------------------------------------------

@rsps.activate
def test_get_transaction_status_by_merchant_reference(client, base_url):
    merchant_ref = "3bf267326"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/transfer_notification_controller/merchant/transaction-query",
        json={
            "message": "Transaction data found",
            "success": True,
            "data": {
                "merchant_transaction_reference": merchant_ref,
                "transaction_status": "Completed",
                "amount_received": 20.28,
                "transaction_type": "Card",
                "status_reason": "Payment Approved",
            },
        },
        status=200,
    )

    resp = client.virtual_accounts.get_transaction_status_by_merchant_reference(merchant_ref)

    sent = rsps.calls[0].request
    assert f"merchant_reference={merchant_ref}" in sent.url
    assert sent.headers.get("X-TenantID") in (None, "")
    assert resp["data"]["transaction_status"] == "Completed"


@rsps.activate
def test_get_transaction_status_by_merchant_reference_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/transfer_notification_controller/merchant/transaction-query",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.virtual_accounts.get_transaction_status_by_merchant_reference("missing")


# --------------------------------------------------
# Fund Test Virtual Account (sandbox)
# --------------------------------------------------

@rsps.activate
def test_fund_test_virtual_account_dynamic(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/payaza/virtual_account/fund_test_virtual_account",
        json={"message": "Payment Notification successful", "success": True},
        status=200,
    )

    resp = client.virtual_accounts.fund_test_virtual_account(
        account_name="Payaza(Test DVA)",
        account_number="4030904675",
        transaction_amount=1000,
        currency="NGN",
        source_account_number="0123456789",
        source_account_name="Jill Stones",
        source_bank_name="Test Bank",
        initiation_transaction_reference="Ref1234567890",
    )

    import json
    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["account_number"] == "4030904675"
    assert body["transaction_amount"] == "1000"  # sent as string
    assert body["initiation_transaction_reference"] == "Ref1234567890"
    assert sent.headers.get("X-TenantID") in (None, "")
    assert resp["message"] == "Payment Notification successful"


@rsps.activate
def test_fund_test_virtual_account_static_without_ref(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/payaza/virtual_account/fund_test_virtual_account",
        json={"message": "Payment Notification successful", "success": True},
        status=200,
    )

    resp = client.virtual_accounts.fund_test_virtual_account(
        account_name="Payaza(Test SVA)",
        account_number="3010066808",
        transaction_amount="500.50",
        source_account_number="0123456789",
        source_account_name="Jill Stones",
        source_bank_name="Test Bank",
    )

    import json
    body = json.loads(rsps.calls[0].request.body)
    assert body["transaction_amount"] == "500.50"
    assert "initiation_transaction_reference" not in body
    assert resp["success"] is True


@rsps.activate
def test_fund_test_virtual_account_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/merchant-collection/payaza/virtual_account/fund_test_virtual_account",
        json={"message": "Invalid account number"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.virtual_accounts.fund_test_virtual_account(
            account_name="Bad",
            account_number="000",
            transaction_amount=100,
            source_account_number="1",
            source_account_name="X",
            source_bank_name="Y",
        )

# --------------------------------------------------
# GHS / KES (added in 1.1.0)
# --------------------------------------------------

VA_CREATE = "/live/merchant-collection/merchant/virtual_account/generate_virtual_account"


@rsps.activate
def test_create_ghs_static_virtual_account_without_bvn(client, base_url):
    rsps.add(rsps.POST, f"{base_url}{VA_CREATE}", json={"status": True}, status=200)

    client.virtual_accounts.create_static_virtual_account(
        account_name="Kofi Mensah",
        bank_code="1241",
        account_reference="ghs-ref-1",
        customer_first_name="Kofi",
        customer_last_name="Mensah",
        customer_email="kofi@example.com",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["bank_code"] == "1241"
    assert body["account_type"] == "Static"
    assert "bvn" not in body
    assert "bvn_validated" not in body
    assert "customer_phone_number" not in body


@rsps.activate
def test_create_kes_static_virtual_account(client, base_url):
    rsps.add(rsps.POST, f"{base_url}{VA_CREATE}", json={"status": True}, status=200)

    client.virtual_accounts.create_kes_static_virtual_account(
        account_name="Test KES VA",
        account_reference="kes-ref-1",
    )

    sent = rsps.calls[0].request
    assert json.loads(sent.body) == {
        "account_name": "Test KES VA",
        "account_type": "Static",
        "bank_code": "1678",
        "currency": "KES",
        "account_reference": "kes-ref-1",
    }
    assert "X-TenantID" not in sent.headers


@rsps.activate
def test_get_kes_virtual_account_status(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/merchant-collection/merchant/virtual_account/status/kes-ref-1",
        json={"status": True, "data": {"account_status": "Active", "virtual_account_number": "1234567890"}},
        status=200,
    )

    resp = client.virtual_accounts.get_kes_virtual_account_status("kes-ref-1")

    assert resp["data"]["account_status"] == "Active"
