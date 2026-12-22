"""
Example: Create, update, list, deactivate/activate a payment link

Run with:
    python examples/payment_links.py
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
        created = client.payment_links.create(
            payment_link_name="TechMeetup2027",
            payment_description="Support towards the Tech Meetup 2027",
            has_fixed_amount=True,
            payment_amount=500,
            country_code="NGA",
            currency_code="NGN",
            fee_bearer_type="Customer",
            collect_customer_first_and_last_name=True,
            collect_customer_email=True,
        )
        print("\n=== CREATE ===")
        print(created)
        link_id = (created.get("data") or {}).get("id")

        print("\n=== LIST ===")
        print(client.payment_links.list(page=1, size=10))

        if link_id:
            print("\n=== UPDATE ===")
            print(client.payment_links.update(link_id, success_message="Thank you!"))

            print("\n=== DEACTIVATE / ACTIVATE ===")
            print(client.payment_links.deactivate(link_id))
            print(client.payment_links.activate(link_id))

            print("\n=== TRANSACTIONS ===")
            print(client.payment_links.list_transactions(link_id, page=1))
    except PayazaAPIError as e:
        print("\n=== FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
