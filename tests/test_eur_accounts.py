"""Tests for EUR Accounts."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError

# These endpoints are deprecated in 1.1.0; their warnings are tested in test_deprecations.py.
pytestmark = pytest.mark.filterwarnings("ignore::DeprecationWarning")


# --------------------------------------------------
# Acceptable IDs
# --------------------------------------------------

@rsps.activate
def test_list_acceptable_ids(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/euro/acceptable-ids",
        json={
            "status": True,
            "message": "Country Documents",
            "data": [
                {
                    "country": "France",
                    "countryShort": "FR",
                    "acceptedIDDocuments": {"passport": True, "identityCard": True},
                    "acceptedPOADocuments": {"utilityBill": True},
                }
            ],
        },
        status=200,
    )

    resp = client.eur_accounts.list_acceptable_ids()
    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert resp["data"][0]["countryShort"] == "FR"


# --------------------------------------------------
# Request user / corporate
# --------------------------------------------------

@rsps.activate
def test_request_user_subaccount(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
        json={
            "message": "EUR Account request has been submitted for review.",
            "status": True,
            "creationReference": "ac456ecb-7870-47d4-af23-2dde8563235f",
        },
        status=200,
    )

    resp = client.eur_accounts.request_user_subaccount(
        country="US",
        purpose="Testing",
        main_account_payaza_reference="10987654312",
        id_file="https://example.com/id.jpg",
        id_type="passport",
        poa_file="https://example.com/poa.png",
        poa_type="utilityBill",
        first_name="Steve",
        last_name="Stones",
        id_file_back="https://example.com/id-back.jpg",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["account_type"] == "user"
    assert body["currency"] == "EUR"
    assert body["category"] == "SUB_ACCOUNT"
    assert body["consent"] is True
    assert body["first_name"] == "Steve"
    assert body["id_file_back"] == "https://example.com/id-back.jpg"
    assert rsps.calls[0].request.headers["X-TenantID"] == "test"
    assert resp["creationReference"] == "ac456ecb-7870-47d4-af23-2dde8563235f"


@rsps.activate
def test_request_corporate_subaccount(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
        json={
            "message": "EUR Account request has been submitted for review.",
            "status": True,
            "creationReference": "corp-ref-001",
        },
        status=200,
    )

    director = {
        "id_file": "https://example.com/dir-id.jpg",
        "id_type": "passport",
        "poa_file": "https://example.com/dir-poa.jpg",
        "poa_type": "utilityBill",
    }
    resp = client.eur_accounts.request_corporate_subaccount(
        country="US",
        purpose="Business Expansion",
        company_name="Steve Stones Plc",
        main_account_payaza_reference="10987654312",
        certificate_of_incorporation="https://example.com/coi.jpg",
        directors=[director],
        mermat="https://example.com/mermat.png",
        shareholders=[director],
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["account_type"] == "corporate"
    assert body["company_name"] == "Steve Stones Plc"
    assert len(body["directors"]) == 1
    assert body["mermat"].endswith("mermat.png")
    assert resp["status"] is True


@rsps.activate
def test_request_user_subaccount_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
        json={"message": "Invalid documents"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.eur_accounts.request_user_subaccount(
            country="US",
            purpose="X",
            main_account_payaza_reference="1",
            id_file="https://x/id",
            id_type="passport",
            poa_file="https://x/poa",
            first_name="A",
            last_name="B",
        )


# --------------------------------------------------
# List / get requests
# --------------------------------------------------

@rsps.activate
def test_list_requests(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
        json={
            "message": "Fetch Euro Accounts Requests",
            "status": True,
            "data": [
                {
                    "id": 2278,
                    "account_type": "corporate",
                    "status": "ADMIN_PENDING",
                    "creationReference": "e2ba38e0-485d-4ce8-bb8a-96c99ed10ebd",
                }
            ],
        },
        status=200,
    )

    resp = client.eur_accounts.list_requests()
    sent = rsps.calls[0].request
    assert "category=SUB_ACCOUNT" in sent.url
    assert sent.headers["X-TenantID"] == "test"
    assert resp["data"][0]["account_type"] == "corporate"


@rsps.activate
def test_get_request(client, base_url):
    ref = "ac456ecb-7870-47d4-af23-2dde8563235f"
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/euro/account/{ref}",
        json={
            "id": 2147,
            "country": "FRA",
            "currency": "EUR",
            "status": "PROVIDER_CREATED",
            "account_type": "user",
            "creationReference": ref,
            "first_name": "Steve",
            "last_name": "Stones",
        },
        status=200,
    )

    resp = client.eur_accounts.get_request(ref)
    assert resp["status"] == "PROVIDER_CREATED"
    assert resp["creationReference"] == ref


@rsps.activate
def test_get_request_not_found(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/euro/account/missing",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.eur_accounts.get_request("missing")


# --------------------------------------------------
# List EUR subaccounts
# --------------------------------------------------

@rsps.activate
def test_list_subaccounts(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/enquiry/business",
        json={
            "message": "Account enquiry response",
            "status": True,
            "data": [
                {
                    "id": 3796,
                    "accountName": "Zachery Borer",
                    "payazaAccountReference": "80810030592",
                    "status": "ACTIVE",
                    "currency": "EUR",
                    "accountBalance": 1000,
                }
            ],
        },
        status=200,
    )

    resp = client.eur_accounts.list_subaccounts(
        page_size=10,
        page_number=1,
        currency="EUR",
        search_phrase="",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body == {
        "pageSize": 10,
        "pageNumber": 1,
        "currency": "EUR",
        "searchPhrase": "",
    }
    assert rsps.calls[0].request.headers["X-TenantID"] == "test"
    assert resp["data"][0]["payazaAccountReference"] == "80810030592"


@rsps.activate
def test_list_subaccounts_without_search(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payaza-account/api/v1/subaccounts/merchant/enquiry/business",
        json={"status": True, "data": []},
        status=200,
    )

    client.eur_accounts.list_subaccounts(page_size=5, page_number=1)
    body = json.loads(rsps.calls[0].request.body)
    assert "searchPhrase" not in body
