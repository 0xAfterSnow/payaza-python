"""
Example: Create and view a Payaza sub-account

Sub-accounts are for internal business units only (not external merchants).
mainAccountPayazaReference comes from view_main_accounts().

Run with:
    python examples/sub_accounts.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def get_main_ngn_reference():
    """Resolve main NGN payazaAccountReference for sub-account creation."""
    accounts = client.accounts.view_main_accounts()
    data = accounts.get("data") or []
    for account in data:
        if account.get("currency") == "NGN":
            return account.get("payazaAccountReference")
    if data:
        return data[0].get("payazaAccountReference")
    return None


def create_sub_account():
    main_ref = get_main_ngn_reference()
    if not main_ref:
        print("Could not resolve main account reference — set it manually.")
        main_ref = "100000000"  # replace with your main payazaAccountReference

    try:
        response = client.sub_accounts.create(
            main_account_payaza_reference=main_ref,
            name="Test Sub Account",
            currency="NGN",
            country="NGA",
        )
        print("\n=== CREATE SUB ACCOUNT ===")
        print(response)

        items = response.get("data") or []
        if items:
            sub_ref = items[0].get("payazaAccountReference")
            print(f"Sub-account reference: {sub_ref}")
            return sub_ref
        return None
    except PayazaAPIError as e:
        print("\n=== CREATE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def view_sub_account(sub_ref: str):
    try:
        response = client.sub_accounts.view(sub_ref)
        print("\n=== VIEW SUB ACCOUNT ===")
        print(response)
        for item in response.get("data") or []:
            print(
                f"  {item.get('accountName')}: "
                f"balance={item.get('accountBalance')} "
                f"status={item.get('accountStatus')}"
            )
    except PayazaAPIError as e:
        print("\n=== VIEW FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    ref = create_sub_account()
    if ref:
        view_sub_account(ref)
    # Or view an existing one:
    # view_sub_account("2010000120")
