"""
Example: Refund history and chargeback workflows

Run with:
    python examples/refund_and_chargeback_history.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def refund_history():
    try:
        response = client.refunds.fetch_refund_history(
            page=0,
            size=10,
            refund_status="Success",
            from_date="2024-01-01",
            to_date="2024-12-31",
        )
        print("\n=== REFUND HISTORY ===")
        print(response)
        content = (response.get("data") or {}).get("content") or []
        print(f"Records: {len(content)}")
    except PayazaAPIError as e:
        print("\n=== REFUND HISTORY FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def chargeback_requests():
    try:
        response = client.refunds.list_chargeback_requests(page=0, size=20)
        print("\n=== CHARGEBACK REQUESTS ===")
        print(response)
        return (response.get("data") or {}).get("content") or []
    except PayazaAPIError as e:
        print("\n=== CHARGEBACK REQUESTS FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return []


def respond_to_chargeback(chargeback_id: int, action: str = "reject"):
    """action: 'accept' or 'reject'"""
    try:
        response = client.refunds.accept_or_reject_chargeback(
            action=action,
            chargeback_fk=chargeback_id,
            evidence_url="https://example.com/evidence.pdf",
            comment="Dispute response from merchant",
        )
        print(f"\n=== CHARGEBACK {action.upper()} ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== CHARGEBACK ACTION FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def chargeback_history():
    try:
        response = client.refunds.fetch_chargeback_history(page=0, size=10)
        print("\n=== CHARGEBACK HISTORY ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== CHARGEBACK HISTORY FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    refund_history()
    items = chargeback_requests()
    # if items:
    #     respond_to_chargeback(items[0]["id"], action="reject")
    chargeback_history()
