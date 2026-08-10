"""
Example: Fetch all merchant branches

Run with:
    python examples/list_branches.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def main():
    try:
        response = client.branches.list()
        print("\n=== BRANCHES ===")
        print(response)
        for branch in response.get("data") or []:
            print(
                f"  [{branch.get('branch_id')}] {branch.get('name')} "
                f"— {branch.get('status')} ({branch.get('account_name')})"
            )
        meta = response.get("meta") or {}
        print(f"\nTotal: {meta.get('total', len(response.get('data') or []))}")
    except PayazaAPIError as e:
        print("\n=== LIST BRANCHES FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    main()
