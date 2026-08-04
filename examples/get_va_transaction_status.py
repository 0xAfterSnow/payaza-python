"""
Example: Virtual Account collection transaction status

Query by Payaza transaction reference, or by your merchant reference.

Run with:
    python examples/get_va_transaction_status.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

# Replace with a real reference from your create/fund flow
TRANSACTION_REFERENCE = "Ref1234567890"
MERCHANT_REFERENCE = "Ref1234567890"


def by_transaction_reference():
    try:
        response = client.virtual_accounts.get_transaction_status(
            transaction_reference=TRANSACTION_REFERENCE
        )
        print("\n=== VA TXN STATUS (transaction_reference) ===")
        print(response)
        data = response.get("data") or {}
        print(f"Status: {data.get('transaction_status')} — {data.get('status_reason')}")
    except PayazaAPIError as e:
        print("\n=== STATUS CHECK FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def by_merchant_reference():
    try:
        response = client.virtual_accounts.get_transaction_status_by_merchant_reference(
            merchant_reference=MERCHANT_REFERENCE
        )
        print("\n=== TXN STATUS (merchant_reference) ===")
        print(response)
        data = response.get("data") or {}
        print(f"Status: {data.get('transaction_status')} — {data.get('status_reason')}")
    except PayazaAPIError as e:
        print("\n=== STATUS CHECK FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    by_transaction_reference()
    # by_merchant_reference()
