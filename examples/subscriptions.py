"""
Example: Subscription plans, enroll, lifecycle, charges, invoices

Run with:
    python examples/subscriptions.py
"""

import os
import uuid
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def create_and_list_plans():
    try:
        created = client.subscriptions.create_plan(
            name="Basic Monthly",
            description="Basic tier billed monthly",
            amount=100,
            currency="NGN",
            interval="MONTHLY",
            trial_period_days=0,
            billing_limit=12,
        )
        print("\n=== CREATE PLAN ===")
        print(created)
        plan_code = (created.get("data") or {}).get("planCode")

        listed = client.subscriptions.list_plans(page=0, size=10, status="ACTIVE")
        print("\n=== LIST PLANS ===")
        print(listed)
        return plan_code
    except PayazaAPIError as e:
        print("\n=== PLAN ERROR ===", e.status_code, e.response)
        return None


def create_subscription(plan_code: str):
    try:
        response = client.subscriptions.create(
            customer_email="customer@example.com",
            plan_code=plan_code,
            card_details={
                # Use Payaza test cards from docs
                "cardNumber": "5123456789012346",
                "expiryMonth": "12",
                "expiryYear": "30",
                "securityCode": "123",
                "cardHolderName": "John Doe",
                "present": True,
            },
        )
        print("\n=== CREATE SUBSCRIPTION ===")
        print(response)
        return (response.get("data") or {}).get("id")
    except PayazaAPIError as e:
        print("\n=== CREATE SUB ERROR ===", e.status_code, e.response)
        return None


def lifecycle_and_charges(sub_id: int):
    try:
        print("\n=== GET ===", client.subscriptions.get(sub_id))
        print(
            "\n=== UPCOMING ===",
            client.subscriptions.upcoming_charges(sub_id, count=3),
        )
        print(
            "\n=== CHARGE NOW ===",
            client.subscriptions.charge_now(
                sub_id,
                idempotency_key=f"CHARGE-{uuid.uuid4().hex[:12]}",
            ),
        )
        # client.subscriptions.pause(sub_id, resume_at="2026-12-01T00:00:00")
        # client.subscriptions.resume(sub_id)
        # client.subscriptions.change_plan(sub_id, new_plan_code="PLN_OTHER", effective="NEXT_CYCLE")
        # client.subscriptions.cancel(sub_id, reason="customer_request")
    except PayazaAPIError as e:
        print("\n=== LIFECYCLE/CHARGE ERROR ===", e.status_code, e.response)


def history_and_invoices(sub_id: int):
    try:
        print(
            "\n=== CHARGES ===",
            client.subscriptions.list_charges(sub_id, page=0, size=10),
        )
        print(
            "\n=== EVENTS ===",
            client.subscriptions.list_events(sub_id, page=0, size=10),
        )
        print(
            "\n=== INVOICES ===",
            client.subscriptions.list_invoices(
                page=0,
                size=10,
                status="PAID",
                subscription_id=sub_id,
                from_date="2026-01-01",
                to_date="2026-12-31",
            ),
        )
    except PayazaAPIError as e:
        print("\n=== HISTORY ERROR ===", e.status_code, e.response)


if __name__ == "__main__":
    plan = create_and_list_plans()
    # if plan:
    #     sub_id = create_subscription(plan)
    #     if sub_id:
    #         lifecycle_and_charges(sub_id)
    #         history_and_invoices(sub_id)
