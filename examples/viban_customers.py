"""
Example: Register a vIBAN customer (KYC) and request a USD account

Your server IP must be whitelisted on the Payaza dashboard.
Re-sending the same customer_reference updates the customer.

Run with:
    python examples/viban_customers.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)


if __name__ == "__main__":
    try:
        resp = client.customers.create_or_update(
            customer_reference="customer_account_001",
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
                {
                    "type": "IDENTITY_DOCUMENT",
                    "side": "FRONT",
                    "url": "https://your-bucket.s3.amazonaws.com/kyc/john-doe-id.png",
                },
            ],
            account=["USD"],
            idempotency_key="customer_account_001-create-1",  # reuse when retrying
        )
        print("\n=== CREATE / UPDATE CUSTOMER ===")
        print(resp)

        print("\n=== GET CUSTOMER ===")
        print(client.customers.get("customer_account_001"))

        print("\n=== LIST CUSTOMERS ===")
        print(client.customers.list(page_number=0, page_size=20))
    except PayazaAPIError as e:
        print("\n=== FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
