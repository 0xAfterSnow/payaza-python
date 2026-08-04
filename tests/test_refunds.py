"""Tests for Refunds and Chargebacks."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError


# --------------------------------------------------
# Initiate Refund
# --------------------------------------------------

@rsps.activate
def test_initiate_refund_success(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/refund/merchant/api/refund",
        json={
            "message": "Operation Completed",
            "data": {
                "message": "Refund Processed Successfully",
                "refund_transaction_reference": "RF20230228-LDUUSD",
                "payment_transaction_reference": "APRQWE1001",
                "status": "SUCCESS",
                "original_transaction_amount": 0.05,
                "refunded_amount": 0.05,
                "successful": True,
            },
        },
        status=200,
    )

    resp = client.refunds.initiate_refund(
        transaction_reference="APRQWE1001",
        refund_amount=0.05,
        refund_reason="Refund",
    )

    sent = rsps.calls[0].request
    body = json.loads(sent.body)
    assert body == {
        "transaction_reference": "APRQWE1001",
        "refund_amount": 0.05,
        "refund_reason": "Refund",
    }
    # Refunds: no X-TenantID / X-ProductID
    assert sent.headers.get("X-TenantID") in (None, "")
    assert sent.headers.get("X-ProductID") in (None, "")
    assert resp["data"]["status"] == "SUCCESS"
    assert resp["data"]["refund_transaction_reference"] == "RF20230228-LDUUSD"


@rsps.activate
def test_initiate_refund_without_reason(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/refund/merchant/api/refund",
        json={"message": "Operation Completed", "data": {"successful": True}},
        status=200,
    )

    client.refunds.initiate_refund(
        transaction_reference="TXN-1",
        refund_amount=10,
    )
    body = json.loads(rsps.calls[0].request.body)
    assert "refund_reason" not in body


@rsps.activate
def test_initiate_refund_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/refund/merchant/api/refund",
        json={"message": "Transaction not found"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.refunds.initiate_refund(
            transaction_reference="missing",
            refund_amount=1,
        )


# --------------------------------------------------
# Fetch Refund History
# --------------------------------------------------

@rsps.activate
def test_fetch_refund_history(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/refund/merchant/api/refund_history",
        json={
            "status": "success",
            "message": "Refund History Success.",
            "data": {
                "content": [
                    {
                        "id": 28824,
                        "refund_amount": 0.05,
                        "mpgs_refund_status": "SUCCESS",
                        "refund_transaction_id": "RF20230228-LDUUSD",
                    }
                ]
            },
        },
        status=200,
    )

    resp = client.refunds.fetch_refund_history(
        page=0,
        size=10,
        refund_status="Success",
        from_date="2024-01-01",
        to_date="2024-12-31",
        currency="USD",
        refund_reference="RF20230228-LDUUSD",
    )

    sent = rsps.calls[0].request
    assert "page=0" in sent.url
    assert "size=10" in sent.url
    assert "refund_status=Success" in sent.url
    assert "from=2024-01-01" in sent.url
    assert "to=2024-12-31" in sent.url
    assert "currency=USD" in sent.url
    assert "refund_reference=RF20230228-LDUUSD" in sent.url
    assert sent.headers.get("X-TenantID") in (None, "")
    assert resp["status"] == "success"
    assert len(resp["data"]["content"]) == 1


@rsps.activate
def test_fetch_refund_history_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/refund/merchant/api/refund_history",
        json={"message": "Bad request"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.refunds.fetch_refund_history(page=0, size=10, refund_status="Success")


# --------------------------------------------------
# Chargeback Requests
# --------------------------------------------------

@rsps.activate
def test_list_chargeback_requests(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/chargeback_requests",
        json={
            "status": "success",
            "message": "Chargeback Request Success",
            "data": {
                "content": [
                    {
                        "id": 39,
                        "transaction_reference": "QA-PL-1KBPSCJCRD60143",
                        "chargeback_status": "Pending",
                        "reason_message": "fraudulent transaction",
                    }
                ]
            },
        },
        status=200,
    )

    resp = client.refunds.list_chargeback_requests(
        page=0,
        size=20,
        from_date="2024-01-01",
        to_date="2024-12-31",
    )

    sent = rsps.calls[0].request
    assert "page=0" in sent.url
    assert "size=20" in sent.url
    assert "from=2024-01-01" in sent.url
    assert resp["data"]["content"][0]["id"] == 39


@rsps.activate
def test_list_chargeback_requests_with_txn_filter(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/chargeback_requests",
        json={"status": "success", "data": {"content": []}},
        status=200,
    )

    client.refunds.list_chargeback_requests(
        page=1,
        size=5,
        transaction_reference="TXN-ABC",
    )
    assert "transaction_reference=TXN-ABC" in rsps.calls[0].request.url


# --------------------------------------------------
# Accept / Reject Chargeback
# --------------------------------------------------

@rsps.activate
def test_accept_chargeback(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/accept_reject_chargeback",
        json={"status": "success", "message": "Chargeback accept Success"},
        status=200,
    )

    resp = client.refunds.accept_or_reject_chargeback(
        action="accept",
        chargeback_fk=39,
        evidence_url="https://evidence.url",
        comment="Test",
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body == {
        "action": "accept",
        "chargeback_fk": 39,
        "evidence_url": "https://evidence.url",
        "comment": "Test",
    }
    assert rsps.calls[0].request.headers.get("X-TenantID") in (None, "")
    assert resp["message"] == "Chargeback accept Success"


@rsps.activate
def test_reject_chargeback(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/accept_reject_chargeback",
        json={"status": "success", "message": "Chargeback reject Success"},
        status=200,
    )

    resp = client.refunds.accept_or_reject_chargeback(
        action="reject",
        chargeback_fk=39,
        evidence_url="https://evidence.url/docs.pdf",
    )
    body = json.loads(rsps.calls[0].request.body)
    assert body["action"] == "reject"
    assert "comment" not in body
    assert resp["message"] == "Chargeback reject Success"


@rsps.activate
def test_accept_or_reject_chargeback_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/accept_reject_chargeback",
        json={"message": "Invalid chargeback"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.refunds.accept_or_reject_chargeback(
            action="accept",
            chargeback_fk=0,
            evidence_url="https://x",
        )


# --------------------------------------------------
# Chargeback History
# --------------------------------------------------

@rsps.activate
def test_fetch_chargeback_history(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/chargeback_transaction_history",
        json={
            "status": "success",
            "message": "Chargeback History Success",
            "data": {
                "content": [
                    {
                        "id": 39,
                        "chargeback_status": "Accepted",
                        "accepted": True,
                    }
                ],
                "total": 1,
            },
        },
        status=200,
    )

    resp = client.refunds.fetch_chargeback_history(
        page=0,
        size=10,
        transaction_reference="PL1KBPSCJCRD60143",
        from_date="2024-07-01",
        to_date="2024-07-31",
    )

    sent = rsps.calls[0].request
    assert "page=0" in sent.url
    assert "size=10" in sent.url
    assert "transaction_reference=PL1KBPSCJCRD60143" in sent.url
    assert "from=2024-07-01" in sent.url
    assert resp["data"]["content"][0]["accepted"] is True


@rsps.activate
def test_fetch_chargeback_history_error(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/refund-chargeback/chargeback/merchant/api/chargeback_transaction_history",
        json={"message": "Error"},
        status=500,
    )

    with pytest.raises(PayazaAPIError):
        client.refunds.fetch_chargeback_history(page=0, size=10)
