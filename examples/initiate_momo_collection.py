"""
Example: Initiate a MoMo / XOF / ZAR collection

Requires X-TenantID + X-ProductID: app (set automatically when sandbox=True).

Run with:
    python examples/initiate_momo_collection.py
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


def collect_kes():
    """Standard MoMo (Kenya Safaricom) — customer approves USSD/app prompt."""
    ref = f"KES-{uuid.uuid4().hex[:10].upper()}"
    try:
        response = client.momo_collections.process_collection(
            amount=200.27,
            customer_number="233123456789",  # replace with test number format for KES
            transaction_reference=ref,
            transaction_description="Test MoMo Payment",
            customer_bank_code="SAFKEN",
            currency_code="KES",
            customer_email="customer@example.com",
            customer_first_name="Robert",
            customer_last_name="Stones",
            customer_phone_number="254712345678",
            country_code="KE",
        )
        print("\n=== KES MOMO COLLECTION ===")
        print(response)
        return ref
    except PayazaAPIError as e:
        print("\n=== KES COLLECTION FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def collect_xof_orange():
    """
    XOF Orange CI — may require OTP.
    Sandbox OTP-required number: 2251114462945, OTP: 4567
    """
    ref = f"XOF-{uuid.uuid4().hex[:10].upper()}"
    try:
        response = client.momo_collections.process_collection(
            amount=350,
            customer_number="2251114462945",
            transaction_reference=ref,
            transaction_description="Test XOF Payment",
            customer_bank_code="MOMCIV",
            currency_code="XOF",
            customer_email="johndoe@yahoo.com",
            customer_first_name="John",
            customer_last_name="Doe",
            customer_phone_number="2251114462945",
            country_code="CI",
            redirect_url="https://example.com/callback",
        )
        print("\n=== XOF COLLECTION ===")
        print(response)

        if response.get("requires_otp"):
            otp_resp = client.momo_collections.process_otp(
                payment_token=response["payment_token"],
                otp_code="4567",
                payee=response["payee"],
                payment_method=response["payment_method"],
                transaction_reference=ref,
                transaction_channel=response["transaction_channel"],
                country_code="CI",
            )
            print("\n=== XOF OTP RESPONSE ===")
            print(otp_resp)
        return ref
    except PayazaAPIError as e:
        print("\n=== XOF COLLECTION FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


def collect_zar_eft():
    """ZAR EFT — redirect customer to payment_completion_url."""
    ref = f"ZAR-{uuid.uuid4().hex[:10].upper()}"
    try:
        response = client.momo_collections.process_collection(
            amount=10,
            transaction_reference=ref,
            transaction_description="Test ZAR Payment",
            customer_bank_code="EFTZAR",
            currency_code="ZAR",
            customer_email="johndoe@gmail.com",
            customer_first_name="John",
            customer_last_name="Doe",
            redirect_url="https://example.com/return",
            customer_phone_number="08166750025",
            country_code="ZA",
        )
        print("\n=== ZAR EFT COLLECTION ===")
        print(response)
        return ref
    except PayazaAPIError as e:
        print("\n=== ZAR COLLECTION FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
        return None


if __name__ == "__main__":
    collect_kes()
    # collect_xof_orange()
    # collect_zar_eft()
