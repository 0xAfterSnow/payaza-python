"""
Example: Create a KES static virtual account and poll until it is ready

KES accounts are created asynchronously and Payaza sends no webhook,
so poll the status endpoint with the same account_reference.

The KES provider (bank_code 1678) must be enabled for your merchant
account. If it is not, Payaza returns "The virtual account provider you
specified does not exist". Ask Payaza support to enable it.

Run with:
    python examples/create_kes_virtual_account.py
"""

import os
import time
import uuid

from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


if __name__ == "__main__":
    account_reference = f"kes-{uuid.uuid4().hex[:12]}"
    try:
        print("\n=== CREATE KES VA ===")
        print(
            client.virtual_accounts.create_kes_static_virtual_account(
                account_name="Test KES VA",
                account_reference=account_reference,
            )
        )

        for attempt in range(10):
            status = client.virtual_accounts.get_kes_virtual_account_status(account_reference)
            data = status.get("data") or {}
            print(f"attempt {attempt + 1}: {data.get('account_status')}")
            if data.get("account_status") == "Active":
                print("\n=== READY ===")
                print(status)
                break
            time.sleep(5)
    except PayazaAPIError as e:
        print("\n=== FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
