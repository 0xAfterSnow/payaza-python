"""
Example: Create, list, update, and delete split settlement accounts

split_value is the portion YOU (merchant) retain; remainder goes to beneficiary.
Use the returned data.code with Checkout when charging.

Run with:
    python examples/split_settlements.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


def create_split():
    try:
        response = client.split_settlements.create(
            account_no="0123456789",
            account_name="John Doe",
            bank_code="000001",  # use a valid bank code for your currency
            name="Vendor Split Account",
            email="johndoe@gmail.com",
            currency="NGN",
            country="NGA",
            split_type="PERCENTAGE",
            split_value=20,  # you keep 20%; beneficiary gets 80%
        )
        print("\n=== CREATE SPLIT ACCOUNT ===")
        print(response)
        data = response.get("data") or {}
        print(f"id={data.get('id')} code={data.get('code')}")
        return data.get("id")
    except PayazaAPIError as e:
        print("\n=== CREATE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def list_splits():
    try:
        response = client.split_settlements.list(page=1, size=10)
        print("\n=== LIST SPLIT ACCOUNTS ===")
        print(response)
        items = (response.get("data") or {}).get("items") or []
        for item in items:
            print(
                f"  id={item.get('id')} "
                f"{item.get('name')} "
                f"{item.get('split_type')}={item.get('split_value')} "
                f"active={item.get('active')}"
            )
        return items
    except PayazaAPIError as e:
        print("\n=== LIST FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return []


def update_split(split_id: int):
    try:
        response = client.split_settlements.update(
            split_id,
            active=True,
            split_type="PERCENTAGE",
            split_value=15,
        )
        print("\n=== UPDATE SPLIT ACCOUNT ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== UPDATE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


def delete_split(split_id: int):
    try:
        response = client.split_settlements.delete(split_id)
        print("\n=== DELETE SPLIT ACCOUNT ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== DELETE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    split_id = create_split()
    list_splits()
    if split_id:
        update_split(split_id)
        # delete_split(split_id)  # uncomment to remove
