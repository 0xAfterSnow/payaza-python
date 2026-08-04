"""Tests for Sub Accounts."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError


CREATE_URL = "/live/payaza-account/api/v1/subaccounts/merchant"
VIEW_URL = "/live/payaza-account/api/v1/subaccounts/merchant/enquiry"


# --------------------------------------------------
# Create
# --------------------------------------------------

@rsps.activate
def test_create_sub_account(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{CREATE_URL}",
        json={
            "message": "New account created",
            "status": True,
            "data": [
                {
                    "id": 1110,
                    "accountName": "Test Sub Account",
                    "accountStatus": "ACTIVE",
                    "accountBalance": 0,
                    "currency": "NGN",
                    "country": "NGA",
                    "payazaAccountReference": "2010000120",
                    "virtualAccounts": [
                        {
                            "accountNumber": "9977719429",
                            "accountName": "MERCHANT(Test Sub Account)",
                            "bankCode": "000023",
                        }
                    ],
                }
            ],
        },
        status=200,
    )

    resp = client.sub_accounts.create(
        main_account_payaza_reference="100000000",
        name="Test Sub Account",
        currency="NGN",
        country="NGA",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    # API expects camelCase
    assert body == {
        "mainAccountPayazaReference": "100000000",
        "name": "Test Sub Account",
        "currency": "NGN",
        "country": "NGA",
    }
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["status"] is True
    assert resp["data"][0]["payazaAccountReference"] == "2010000120"


@rsps.activate
def test_create_sub_account_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{CREATE_URL}",
        json={"message": "Invalid main account reference"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.sub_accounts.create(
            main_account_payaza_reference="bad",
            name="X",
            currency="NGN",
            country="NGA",
        )


# --------------------------------------------------
# View
# --------------------------------------------------

@rsps.activate
def test_view_sub_account(client, base_url):
    ref = "2010000120"
    rsps.add(
        rsps.GET,
        f"{base_url}{VIEW_URL}/{ref}",
        json={
            "message": "Account details fetched",
            "status": True,
            "data": [
                {
                    "id": 1110,
                    "accountName": "Test Sub Account",
                    "accountStatus": "ACTIVE",
                    "accountBalance": 0,
                    "payazaAccountReference": ref,
                    "currency": "NGN",
                    "pnc": False,
                    "pnd": False,
                }
            ],
        },
        status=200,
    )

    resp = client.sub_accounts.view(ref)

    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert resp["data"][0]["accountStatus"] == "ACTIVE"


@rsps.activate
def test_view_sub_account_not_found(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{VIEW_URL}/missing",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError) as excinfo:
        client.sub_accounts.view("missing")

    assert excinfo.value.status_code == 404
