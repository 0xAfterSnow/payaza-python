"""
Example: Initiate a card refund and optionally check refund status

Run with:
    python examples/initiate_refund.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

# Original successful card charge reference
TRANSACTION_REFERENCE = "APRQWE1001"
REFUND_AMOUNT = 0.05


def initiate():
    try:
        response = client.refunds.initiate_refund(
            transaction_reference=TRANSACTION_REFERENCE,
            refund_amount=REFUND_AMOUNT,
            refund_reason="Customer requested refund",
        )
        print("\n=== INITIATE REFUND ===")
        print(response)

        refund_ref = (response.get("data") or {}).get("refund_transaction_reference")
        if refund_ref:
            status = client.collections.check_refund_status(refund_ref)
            print("\n=== REFUND STATUS (card charge API) ===")
            print(status)
        return response
    except PayazaAPIError as e:
        print("\n=== REFUND FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


if __name__ == "__main__":
    initiate()
