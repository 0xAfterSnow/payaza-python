"""
Example: Fund a test virtual account (sandbox only)

Simulates a customer payment into a dynamic or static VA so you can
test webhooks and status queries without a real bank transfer.

Run with:
    python examples/fund_test_virtual_account.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

# Replace with values from create_dynamic / create_static virtual account
ACCOUNT_NAME = "Payaza(John Doe)"
ACCOUNT_NUMBER = "7000546933"
# Required for dynamic VAs (use the account_reference / transaction ref from create)
INITIATION_TXN_REF = "VA-537b8ab79ea2"


def fund_dynamic():
    try:
        response = client.virtual_accounts.fund_test_virtual_account(
            account_name=ACCOUNT_NAME,
            account_number=ACCOUNT_NUMBER,
            transaction_amount=1000,
            currency="NGN",
            source_account_number="0123456789",
            source_account_name="John Doe",
            source_bank_name="Test Bank",
            initiation_transaction_reference=INITIATION_TXN_REF,
        )
        print("\n=== FUND TEST VA (DYNAMIC) ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== FUND FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def fund_static():
    """Static/reserved VAs omit initiation_transaction_reference."""
    try:
        response = client.virtual_accounts.fund_test_virtual_account(
            account_name="Payaza(Test SVA)",
            account_number="3010066808",
            transaction_amount=500,
            currency="NGN",
            source_account_number="0123456789",
            source_account_name="Jill Stones",
            source_bank_name="Test Bank",
        )
        print("\n=== FUND TEST VA (STATIC) ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== FUND FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    fund_dynamic()
    # fund_static()  # uncomment for static VA testing
