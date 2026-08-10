"""Tests for Subscriptions (plans, lifecycle, charges, reads, invoices)."""

import json

import pytest
import responses as rsps

from payaza import PayazaAPIError

BASE = "/live/subscription/api/v1"


# --------------------------------------------------
# Plans
# --------------------------------------------------

@rsps.activate
def test_create_plan(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscription-plans",
        json={
            "success": True,
            "message": "Plan created",
            "data": {"planCode": "PLN_821DCFD", "name": "Basic Monthly Instant"},
        },
        status=200,
    )

    resp = client.subscriptions.create_plan(
        name="Basic Monthly Instant",
        description="Basic tier billed monthly",
        amount=100,
        currency="NGN",
        interval="MONTHLY",
        trial_period_days=2,
        billing_limit=1,
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["trialPeriodDays"] == 2
    assert body["billingLimit"] == 1
    assert body["interval"] == "MONTHLY"
    assert rsps.calls[0].request.headers.get("X-TenantID") in (None, "")
    assert resp["data"]["planCode"] == "PLN_821DCFD"


@rsps.activate
def test_list_plans(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscription-plans",
        json={"success": True, "data": {"content": [{"planCode": "PLN_1"}]}},
        status=200,
    )

    resp = client.subscriptions.list_plans(page=0, size=10, status="ACTIVE")
    url = rsps.calls[0].request.url
    assert "page=0" in url
    assert "size=10" in url
    assert "status=ACTIVE" in url
    assert resp["data"]["content"][0]["planCode"] == "PLN_1"


@rsps.activate
def test_get_plan(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscription-plans/PLN_DD41251",
        json={"success": True, "data": {"planCode": "PLN_DD41251", "amount": 800}},
        status=200,
    )

    resp = client.subscriptions.get_plan("PLN_DD41251")
    assert resp["data"]["amount"] == 800


@rsps.activate
def test_update_plan(client, base_url):
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/subscription-plans/PLN_1",
        json={"success": True, "message": "Updated", "data": {"name": "Pro Monthly Plus"}},
        status=200,
    )

    resp = client.subscriptions.update_plan(
        "PLN_1",
        name="Pro Monthly Plus",
        description="Updated monthly subscription",
        trial_period_days=7,
        billing_limit=24,
    )
    body = json.loads(rsps.calls[0].request.body)
    assert body == {
        "name": "Pro Monthly Plus",
        "description": "Updated monthly subscription",
        "trialPeriodDays": 7,
        "billingLimit": 24,
    }
    assert resp["success"] is True


@rsps.activate
def test_create_plan_error(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscription-plans",
        json={"message": "Invalid amount"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.subscriptions.create_plan(
            name="X",
            amount=-1,
            currency="NGN",
            interval="MONTHLY",
            trial_period_days=0,
        )


# --------------------------------------------------
# Create / get / list subscription
# --------------------------------------------------

@rsps.activate
def test_create_subscription(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscriptions",
        json={"success": True, "data": {"id": 10, "status": "ACTIVE"}},
        status=200,
    )

    resp = client.subscriptions.create(
        customer_email="johndoe@gmail.com",
        plan_code="PLN_906FE4B",
        card_details={
            "cardNumber": "5123456789012346",
            "expiryMonth": "01",
            "expiryYear": "30",
            "securityCode": "123",
            "cardHolderName": "John Doe",
            "present": True,
        },
    )

    body = json.loads(rsps.calls[0].request.body)
    assert body["customerEmail"] == "johndoe@gmail.com"
    assert body["planCode"] == "PLN_906FE4B"
    assert body["cardDetails"]["cardHolderName"] == "John Doe"
    assert resp["data"]["id"] == 10


@rsps.activate
def test_get_subscription(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions/10",
        json={"success": True, "data": {"id": 10, "status": "ACTIVE"}},
        status=200,
    )

    resp = client.subscriptions.get(10)
    assert resp["data"]["status"] == "ACTIVE"


@rsps.activate
def test_list_subscriptions(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions",
        json={"success": True, "data": {"content": [{"id": 1}]}},
        status=200,
    )

    resp = client.subscriptions.list(page=0, size=20, status="ACTIVE")
    url = rsps.calls[0].request.url
    assert "status=ACTIVE" in url
    assert resp["data"]["content"][0]["id"] == 1


# --------------------------------------------------
# Lifecycle
# --------------------------------------------------

@rsps.activate
def test_cancel_subscription(client, base_url):
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/subscriptions/10/cancel",
        json={"success": True, "data": {"status": "CANCELLED"}},
        status=200,
    )

    resp = client.subscriptions.cancel(10, reason="customer_request")
    body = json.loads(rsps.calls[0].request.body)
    assert body == {"reason": "customer_request"}
    assert resp["data"]["status"] == "CANCELLED"


@rsps.activate
def test_pause_and_resume(client, base_url):
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/subscriptions/10/pause",
        json={"success": True, "data": {"status": "PAUSED"}},
        status=200,
    )
    rsps.add(
        rsps.PATCH,
        f"{base_url}{BASE}/subscriptions/10/resume",
        json={"success": True, "data": {"status": "ACTIVE"}},
        status=200,
    )

    paused = client.subscriptions.pause(10, resume_at="2026-08-01T00:00:00")
    assert json.loads(rsps.calls[0].request.body)["resumeAt"] == "2026-08-01T00:00:00"
    assert paused["data"]["status"] == "PAUSED"

    resumed = client.subscriptions.resume(10)
    assert resumed["data"]["status"] == "ACTIVE"


@rsps.activate
def test_change_plan(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscriptions/10/change-plan",
        json={"success": True, "message": "Plan changed"},
        status=200,
    )

    resp = client.subscriptions.change_plan(
        10,
        new_plan_code="PLAN-XY99ZZ00",
        effective="NEXT_CYCLE",
        prorate=True,
    )
    body = json.loads(rsps.calls[0].request.body)
    assert body == {
        "newPlanCode": "PLAN-XY99ZZ00",
        "effective": "NEXT_CYCLE",
        "prorate": True,
    }
    assert resp["success"] is True


# --------------------------------------------------
# Charges
# --------------------------------------------------

@rsps.activate
def test_charge_now(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscriptions/10/charge-now",
        json={"success": True, "data": {"status": "SUCCESS"}},
        status=200,
    )

    resp = client.subscriptions.charge_now(10, idempotency_key="CHARGE-NOW-001")
    body = json.loads(rsps.calls[0].request.body)
    assert body == {"idempotencyKey": "CHARGE-NOW-001"}
    assert resp["data"]["status"] == "SUCCESS"


@rsps.activate
def test_charge_custom(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}{BASE}/subscriptions/10/charge-custom",
        json={"success": True, "data": {"status": "SUCCESS"}},
        status=200,
    )

    resp = client.subscriptions.charge_custom(
        10,
        amount=100.0,
        currency="NGN",
        description="Additional Storage",
        idempotency_key="OFFCYCLE-001",
        counts_as_cycle=False,
    )
    body = json.loads(rsps.calls[0].request.body)
    assert body["amount"] == 100.0
    assert body["idempotencyKey"] == "OFFCYCLE-001"
    assert body["countsAsCycle"] is False
    assert resp["success"] is True


# --------------------------------------------------
# History / upcoming
# --------------------------------------------------

@rsps.activate
def test_list_charges_and_events(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions/10/charges",
        json={"success": True, "data": {"content": []}},
        status=200,
    )
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions/10/events",
        json={"success": True, "data": {"content": [{"type": "CREATED"}]}},
        status=200,
    )

    charges = client.subscriptions.list_charges(10, page=0, size=10)
    assert "page=0" in rsps.calls[0].request.url
    assert charges["success"] is True

    events = client.subscriptions.list_events(10, page=0, size=10)
    assert events["data"]["content"][0]["type"] == "CREATED"


@rsps.activate
def test_upcoming_charges(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions/10/upcoming",
        json={
            "success": True,
            "data": [{"chargeDate": "2026-09-01", "amount": 100, "currency": "NGN"}],
        },
        status=200,
    )

    resp = client.subscriptions.upcoming_charges(10, count=5)
    assert "count=5" in rsps.calls[0].request.url
    assert resp["data"][0]["amount"] == 100


# --------------------------------------------------
# Invoices
# --------------------------------------------------

@rsps.activate
def test_list_invoices(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/invoices",
        json={"success": True, "data": {"content": []}},
        status=200,
    )

    resp = client.subscriptions.list_invoices(
        page=0,
        size=10,
        status="PAID",
        subscription_id=10,
        from_date="2026-01-01",
        to_date="2026-12-31",
    )
    url = rsps.calls[0].request.url
    assert "subscriptionId=10" in url
    assert "from=2026-01-01" in url
    assert "to=2026-12-31" in url
    assert "status=PAID" in url
    assert resp["success"] is True


@rsps.activate
def test_get_invoice(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/api/v1/invoices/INV-100",
        json={"success": True, "data": {"id": "INV-100"}},
        status=200,
    )

    resp = client.subscriptions.get_invoice("INV-100")
    assert resp["data"]["id"] == "INV-100"


@rsps.activate
def test_get_subscription_not_found(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}{BASE}/subscriptions/999",
        json={"message": "Not found"},
        status=404,
    )

    with pytest.raises(PayazaAPIError):
        client.subscriptions.get(999)
