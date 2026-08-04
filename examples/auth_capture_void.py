"""
Example: Authorize → capture or void a card payment

Pre-authorize a hold, then either capture (settle) or void (release).

Run with:
    python examples/auth_capture_void.py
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


def authorize_hold():
    auth_ref = f"AUTH-{uuid.uuid4().hex[:16].upper()}"
    try:
        response = client.auth_capture.authorize(
            authorization_reference=auth_ref,
            amount=100,
            currency="NGN",
            # Test card — replace with Payaza test cards from docs
            card_number="5123456789012346",
            card_expiry_month="12",
            card_expiry_year="2030",
            card_cvv="123",
            customer_email="customer@example.com",
            customer_name="John Doe",
            order_reference=f"ORD-{uuid.uuid4().hex[:8]}",
            merchant_reference=f"MR-{uuid.uuid4().hex[:8]}",
            expire_in_days=7,
            authorization_redirect_url="https://example.com/checkout/complete",
        )
        print("\n=== AUTHORIZE ===")
        print(response)
        if response.get("do3dsAuth"):
            print("3DS required — render threeDsHtml / redirect to threeDsUrl")
        return auth_ref, response
    except PayazaAPIError as e:
        print("\n=== AUTHORIZE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None, None


def capture_hold(auth_ref: str):
    try:
        response = client.auth_capture.capture(
            authorization_reference=auth_ref,
            capture_reference=f"CAP-{uuid.uuid4().hex[:10].upper()}",
        )
        print("\n=== CAPTURE ===")
        print(response)
        return response
    except PayazaAPIError as e:
        print("\n=== CAPTURE FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def void_hold(auth_ref: str):
    try:
        response = client.auth_capture.void(
            authorization_reference=auth_ref,
            void_reference=f"VOID-{uuid.uuid4().hex[:10].upper()}",
            void_reason="Customer cancellation",
        )
        print("\n=== VOID ===")
        print(response)
        return response
    except PayazaAPIError as e:
        print("\n=== VOID FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def inspect(auth_ref: str):
    try:
        one = client.auth_capture.get_authorization(auth_ref)
        print("\n=== GET AUTHORIZATION ===")
        print(one)

        listed = client.auth_capture.list_authorizations(status="AUTHORIZED", page=0, size=10)
        print("\n=== LIST AUTHORIZATIONS ===")
        print(listed)
    except PayazaAPIError as e:
        print("\n=== READ FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)


if __name__ == "__main__":
    ref, _ = authorize_hold()
    if ref:
        inspect(ref)
        # capture_hold(ref)  # settle
        # void_hold(ref)     # or release (do not capture then void)
