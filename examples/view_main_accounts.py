"""
Example: View Payaza Main Account Details

Retrieves balances, payazaAccountReference values (needed for payouts),
and any virtual accounts linked to your main accounts.

Run with:
    python examples/view_main_accounts.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def view_accounts():
    try:
        response = client.accounts.view_main_accounts()
        print("\n=== PAYAZA MAIN ACCOUNTS ===")
        print(response)

        accounts = response.get("data") or []
        if not accounts:
            print("\nNo accounts returned.")
            return

        print(f"\nFound {len(accounts)} currency account(s):\n")
        for account in accounts:
            currency = account.get("currency")
            reference = account.get("payazaAccountReference")
            balance = account.get("accountBalance")
            status = account.get("status")
            post_no_debit = account.get("postNoDebit")
            print(f"  {currency}:")
            print(f"    reference     = {reference}")
            print(f"    balance       = {balance}")
            print(f"    status        = {status}")
            print(f"    postNoDebit   = {post_no_debit}")
            virtuals = account.get("virtualAccounts") or []
            if virtuals:
                print(f"    virtualAccounts ({len(virtuals)}):")
                for va in virtuals:
                    print(
                        f"      - {va.get('accountNumber')} "
                        f"({va.get('bankCode')}) {va.get('status')}"
                    )
            print()
    except PayazaAPIError as e:
        print("\n=== VIEW MAIN ACCOUNTS FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    view_accounts()
