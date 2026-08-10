"""Tests for Branches."""

import pytest
import responses as rsps

from payaza import PayazaAPIError


@rsps.activate
def test_list_branches_success(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/branches/api/v1/merchant-branches",
        json={
            "message": "Merchant branches fetched successfully",
            "success": True,
            "status": 200,
            "data": [
                {
                    "name": "Mr. Aaron & Sons Co",
                    "status": "Active",
                    "branch_id": 8589,
                    "account_name": "Mr. Aaron & Sons Co",
                    "created_at": "2025-10-24T11:23:18.144631",
                },
                {
                    "name": "A new center",
                    "status": "Active",
                    "branch_id": 5553,
                    "account_name": "Dev Guide 1",
                    "created_at": "2025-02-17T12:41:58.381125",
                },
            ],
            "meta": {"page": 1, "limit": 100, "total": 2},
            "resp_code": "BRN_S200",
        },
        status=200,
    )

    resp = client.branches.list()

    sent = rsps.calls[0].request
    assert sent.headers.get("X-TenantID") in (None, "")
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["success"] is True
    assert len(resp["data"]) == 2
    assert resp["data"][0]["branch_id"] == 8589
    assert resp["meta"]["total"] == 2


@rsps.activate
def test_list_branches_empty(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/branches/api/v1/merchant-branches",
        json={
            "message": "Merchant branches fetched successfully",
            "success": True,
            "status": 200,
            "data": [],
            "meta": {"page": 1, "limit": 100, "total": 0},
            "resp_code": "BRN_S200",
        },
        status=200,
    )

    resp = client.branches.list()
    assert resp["data"] == []
    assert resp["meta"]["total"] == 0


@rsps.activate
def test_list_branches_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/branches/api/v1/merchant-branches",
        json={"message": "Unauthorized"},
        status=401,
    )

    from payaza import PayazaAuthError

    with pytest.raises(PayazaAuthError):
        client.branches.list()
