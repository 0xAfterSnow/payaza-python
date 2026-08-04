"""Tests for account endpoints (main accounts + name enquiry)."""

import responses as rsps
import pytest
from payaza import PayazaAPIError


# --------------------------------------------------
# View Main Accounts (Payaza Account Details)
# --------------------------------------------------

@rsps.activate
def test_view_main_accounts_success(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/enquiry/main",
        json={
            "message": "Account enquiry response",
            "status": True,
            "data": [
                {
                    "id": 1,
                    "accountName": "Test Merchant",
                    "payazaAccountReference": "1010000000",
                    "status": "ACTIVE",
                    "accountBalance": 990.13,
                    "currency": "NGN",
                    "country": "NGA",
                    "postNoDebit": False,
                    "hasVirtualAccounts": True,
                    "virtualAccounts": [
                        {
                            "accountNumber": "99926838326",
                            "accountName": "PAYAZA(Test Merchant)",
                            "bankCode": "000023",
                            "status": "Active",
                        }
                    ],
                },
                {
                    "id": 1658,
                    "accountName": "Test Merchant",
                    "payazaAccountReference": "3010000000",
                    "status": "ACTIVE",
                    "accountBalance": 1000,
                    "currency": "GHS",
                    "country": "GHA",
                    "postNoDebit": True,
                    "hasVirtualAccounts": False,
                    "virtualAccounts": [],
                },
            ],
            "totalCount": 0,
            "responseCode": None,
        },
        status=200,
    )

    resp = client.accounts.view_main_accounts()

    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["status"] is True
    assert len(resp["data"]) == 2
    ngn = resp["data"][0]
    assert ngn["payazaAccountReference"] == "1010000000"
    assert ngn["currency"] == "NGN"
    assert ngn["accountBalance"] == 990.13


@rsps.activate
def test_view_main_accounts_error_raises(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/enquiry/main",
        json={"message": "Authentication failed", "status": False},
        status=401,
    )

    from payaza import PayazaAuthError

    with pytest.raises(PayazaAuthError):
        client.accounts.view_main_accounts()


# --------------------------------------------------
# Fetch Account Details (Name Enquiry)
# --------------------------------------------------

@rsps.activate
def test_fetch_account_details_success(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/provider/enquiry",
        json={
            "status": "success",
            "data": {
                "account_name": "JOHN DOE",
                "account_number": "0123456789",
                "bank_code": "011"
            }
        },
        status=200,
    )

    resp = client.accounts.fetch_account_details(
        currency="NGN",
        bank_code="011",
        account_number="0123456789"
    )

    # Verify request payload and tenant header
    sent = rsps.calls[0].request
    import json
    body = json.loads(sent.body)
    assert "service_payload" in body
    sp = body["service_payload"]
    assert sp["currency"] == "NGN"
    assert sp["bank_code"] == "011"
    assert sp["account_number"] == "0123456789"
    assert sent.headers["X-TenantID"] == "test"

    assert resp["status"] == "success"
    assert resp["data"]["account_name"] == "JOHN DOE"


@rsps.activate
def test_fetch_account_details_not_found(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/provider/enquiry",
        json={
            "status": "error",
            "message": "Account not found"
        },
        status=404,
    )

    with pytest.raises(PayazaAPIError) as excinfo:
        client.accounts.fetch_account_details(
            currency="NGN",
            bank_code="011",
            account_number="0000000000"
        )

    assert excinfo.value.status_code == 404
    assert "Account not found" in str(excinfo.value)


@rsps.activate
def test_fetch_account_details_error_raises(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/provider/enquiry",
        json={"message": "Invalid bank code"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.accounts.fetch_account_details(
            currency="NGN",
            bank_code="999",
            account_number="0123456789"
        )