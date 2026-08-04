"""Tests for Split Settlements."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError

BASE = "/live/settlement/settlement/merchant/split-account"


# --------------------------------------------------
# Create
# --------------------------------------------------

@rsps.activate
def test_create_split_account(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}",
        json={
            "code": "00",
            "success": True,
            "error": None,
            "data": {"code": "SSA_C0900E891783950401871", "id": 114},
            "message": "split account created successfully",
        },
        status=200,
    )

    resp = client.split_settlements.create(
        account_no="0123456789",
        account_name="John Doe",
        bank_code="000001",
        name="John doe",
        email="johndoe@gmail.com",
        currency="NGN",
        country="NGA",
        split_type="PERCENTAGE",
        split_value=2,
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body["split_type"] == "PERCENTAGE"
    assert body["split_value"] == 2
    assert body["account_no"] == "0123456789"
    assert sent.headers["X-TenantID"] == "test"
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["success"] is True
    assert resp["data"]["id"] == 114


@rsps.activate
def test_create_split_account_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}",
        json={"message": "Invalid bank code", "success": False},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.split_settlements.create(
            account_no="0",
            account_name="X",
            bank_code="bad",
            name="X",
            email="x@y.com",
            currency="NGN",
            country="NGA",
            split_type="FLAT",
            split_value=100,
        )


# --------------------------------------------------
# List
# --------------------------------------------------

@rsps.activate
def test_list_split_accounts(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}",
        json={
            "code": "00",
            "success": True,
            "data": {
                "items": [
                    {
                        "id": 116,
                        "code": "SSA_C70E2C391783952664709",
                        "split_type": "FLAT",
                        "split_value": 3000,
                        "active": True,
                    }
                ],
                "page": 1,
                "size": 2,
                "total_elements": 8,
                "has_next": True,
            },
            "message": "split accounts fetched successfully",
        },
        status=200,
    )

    resp = client.split_settlements.list(page=1, size=2)

    sent = rsps.calls[0].request
    assert "page=1" in sent.url
    assert "size=2" in sent.url
    assert sent.headers["X-TenantID"] == "test"
    assert resp["data"]["items"][0]["id"] == 116


@rsps.activate
def test_list_split_accounts_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}",
        json={"message": "Unauthorized"},
        status=401,
    )

    from payaza import PayazaAuthError

    with pytest.raises(PayazaAuthError):
        client.split_settlements.list(page=1, size=10)


# --------------------------------------------------
# Update
# --------------------------------------------------

@rsps.activate
def test_update_split_account_active_only(client, base_url):
    rsps.add(
        rsps.PUT,
        f"{base_url}{BASE}/118",
        json={
            "code": "00",
            "success": True,
            "data": {"id": 118, "active": False},
            "message": "split account updated successfully",
        },
        status=200,
    )

    resp = client.split_settlements.update(118, active=False)

    body = json.loads(rsps.calls[0].request.body)
    assert body == {"active": False}
    assert resp["data"]["active"] is False


@rsps.activate
def test_update_split_account_full(client, base_url):
    rsps.add(
        rsps.PUT,
        f"{base_url}{BASE}/114",
        json={
            "code": "00",
            "success": True,
            "data": {
                "id": 114,
                "split_type": "FLAT",
                "split_value": 5000,
                "active": True,
            },
            "message": "split account updated successfully",
        },
        status=200,
    )

    resp = client.split_settlements.update(
        114,
        active=True,
        account_no="1212121212",
        account_name="Jane Doe",
        bank_code="100004",
        name="Janet Doe",
        email="janetdoe@gmail.com",
        currency="NGN",
        country="NGA",
        split_type="FLAT",
        split_value=5000,
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["active"] is True
    assert body["split_type"] == "FLAT"
    assert body["split_value"] == 5000
    assert body["email"] == "janetdoe@gmail.com"
    assert rsps.calls[0].request.headers["X-TenantID"] == "test"
    assert resp["success"] is True


@rsps.activate
def test_update_split_account_error(client, base_url):
    rsps.add(
        rsps.PUT,
        f"{base_url}{BASE}/999",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.split_settlements.update(999, active=True)


# --------------------------------------------------
# Delete
# --------------------------------------------------

@rsps.activate
def test_delete_split_account(client, base_url):
    rsps.add(
        rsps.DELETE,
        f"{base_url}{BASE}/114",
        json={
            "code": "00",
            "success": True,
            "error": None,
            "data": None,
            "message": "split account deleted successfully",
        },
        status=200,
    )

    resp = client.split_settlements.delete(114)

    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert resp["message"] == "split account deleted successfully"


@rsps.activate
def test_delete_split_account_error(client, base_url):
    rsps.add(
        rsps.DELETE,
        f"{base_url}{BASE}/0",
        json={"message": "Invalid id"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.split_settlements.delete(0)
