"""
Example: Register a vIBAN customer (KYC) and request a USD account

Your server IP must be whitelisted on the Payaza dashboard.
Re-sending the same customer_reference updates the customer.

Payaza downloads every KYC document from its URL, so the URL must be a
real, publicly reachable HTTPS link (e.g. a public S3 object or a signed
URL that has not expired). Set it in your .env:

    VIBAN_DOCUMENT_URL=https://.../id-front.png

Without it, the example skips registration and only lists customers.

Run with:
    python examples/viban_customers.py
"""

import os
import uuid

from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

CUSTOMER_REFERENCE = "customer_account_001"


def print_error(title: str, e: PayazaAPIError) -> None:
    print(f"\n=== {title} FAILED ===")
    print("Status Code:", e.status_code)
    print("Response:", e.response)


def register_customer(document_url: str) -> bool:
    try:
        resp = client.customers.create_or_update(
            customer_reference=CUSTOMER_REFERENCE,
            type="individual",
            email="johndoe@company.com",
            phone="+2348012345679",
            country_code="NG",
            address={
                "street": "123 Main Street",
                "city": "Lagos",
                "subdivision": "Lagos",
                "postal_code": "100001",
                "country_code": "NG",
            },
            individual={
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1990-01-15",
            },
            identifications=[
                # Payaza documents PASSPORT and TIN; "BVN" is rejected as a type.
                {
                    "type": "PASSPORT",
                    "number": "A12345678",
                    "issuing_country": "NG",
                    "issued_on": "2020-01-15",
                    "expires_on": "2030-01-15",
                },
                {"type": "TIN", "number": "12345678-0001", "issuing_country": "NG"},
            ],
            documents=[
                {"type": "IDENTITY_DOCUMENT", "side": "FRONT", "url": document_url},
            ],
            account=["USD"],
            # In a real app, store one key per logical request and reuse it
            # on retries. A fresh key per run keeps this demo repeatable.
            idempotency_key=f"{CUSTOMER_REFERENCE}-{uuid.uuid4().hex[:12]}",
        )
        print("\n=== CREATE / UPDATE CUSTOMER ===")
        print(resp)
        status = (resp.get("data") or {}).get("status")
        if status == "ACTION_REQUIRED":
            print("Payaza needs more info:", (resp.get("data") or {}).get("requirements"))
        return True
    except PayazaAPIError as e:
        print_error("CREATE / UPDATE CUSTOMER", e)
        if (e.response or {}).get("code") == "DOCUMENT_UNAVAILABLE":
            print("Payaza could not download the document. Check that the URL is public HTTPS.")
        return False


def get_customer() -> None:
    try:
        print("\n=== GET CUSTOMER ===")
        print(client.customers.get(CUSTOMER_REFERENCE))
    except PayazaAPIError as e:
        print_error("GET CUSTOMER", e)


def list_customers() -> None:
    try:
        print("\n=== LIST CUSTOMERS ===")
        print(client.customers.list(page_number=0, page_size=20))
    except PayazaAPIError as e:
        print_error("LIST CUSTOMERS", e)


if __name__ == "__main__":
    document_url = os.getenv("VIBAN_DOCUMENT_URL")
    if document_url:
        if register_customer(document_url):
            get_customer()
    else:
        print("VIBAN_DOCUMENT_URL not set: skipping customer registration.")
    list_customers()
