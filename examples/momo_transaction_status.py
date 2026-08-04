"""
Example: MoMo collection status + sandbox test funding

Run with:
    python examples/momo_transaction_status.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

# Replace with a reference from process_collection
TRANSACTION_REFERENCE = "KES-7880657556"
COUNTRY_CODE = "KE"


def check_status():
    try:
        response = client.momo_collections.get_transaction_status(
            transaction_reference=TRANSACTION_REFERENCE,
            country_code=COUNTRY_CODE,
        )
        print("\n=== MOMO TRANSACTION STATUS ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== STATUS CHECK FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def fund_test():
    """Sandbox only — complete a test collection without real customer approval."""
    try:
        response = client.momo_collections.fund_test_collection(
            transaction_reference=TRANSACTION_REFERENCE,
            country_code=COUNTRY_CODE,
        )
        print("\n=== TEST ACCOUNT FUNDING ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== FUNDING FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    check_status()
    # fund_test()  # uncomment after initiating a test collection
