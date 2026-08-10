"""
Example: EUR account requests and subaccount listing

1) List acceptable ID types
2) Request user or corporate EUR subaccount
3) Poll request status via creationReference
4) List active EUR subaccounts

Run with:
    python examples/eur_accounts.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

# Replace with your main account reference (view_main_accounts)
MAIN_REF = "10987654312"


def acceptable_ids():
    try:
        response = client.eur_accounts.list_acceptable_ids()
        print("\n=== ACCEPTABLE IDS ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== ACCEPTABLE IDS FAILED ===")
        print(e.status_code, e.response)


def request_user():
    try:
        response = client.eur_accounts.request_user_subaccount(
            country="US",
            purpose="Testing",
            main_account_payaza_reference=MAIN_REF,
            id_file="https://example.com/passport.jpg",
            id_type="passport",
            poa_file="https://example.com/utility-bill.png",
            poa_type="utilityBill",
            first_name="Steve",
            last_name="Stones",
        )
        print("\n=== REQUEST USER EUR ACCOUNT ===")
        print(response)
        return response.get("creationReference")
    except PayazaAPIError as e:
        print("\n=== REQUEST USER FAILED ===")
        print(e.status_code, e.response)
        return None


def request_corporate():
    kyc = {
        "id_file": "https://example.com/dir-passport.jpg",
        "id_type": "passport",
        "poa_file": "https://example.com/dir-utility.png",
        "poa_type": "utilityBill",
    }
    try:
        response = client.eur_accounts.request_corporate_subaccount(
            country="US",
            purpose="Business Expansion",
            company_name="Example Plc",
            main_account_payaza_reference=MAIN_REF,
            certificate_of_incorporation="https://example.com/coi.jpg",
            directors=[kyc],
            mermat="https://example.com/mermat.png",
        )
        print("\n=== REQUEST CORPORATE EUR ACCOUNT ===")
        print(response)
        return response.get("creationReference")
    except PayazaAPIError as e:
        print("\n=== REQUEST CORPORATE FAILED ===")
        print(e.status_code, e.response)
        return None


def track_request(creation_reference: str):
    try:
        response = client.eur_accounts.get_request(creation_reference)
        print("\n=== GET REQUEST STATUS ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== GET REQUEST FAILED ===")
        print(e.status_code, e.response)


def list_requests():
    try:
        response = client.eur_accounts.list_requests()
        print("\n=== LIST EUR REQUESTS ===")
        print(response)
    except PayazaAPIError as e:
        print("\n=== LIST REQUESTS FAILED ===")
        print(e.status_code, e.response)


def list_subaccounts():
    try:
        response = client.eur_accounts.list_subaccounts(
            page_size=10,
            page_number=1,
            currency="EUR",
        )
        print("\n=== EUR SUBACCOUNTS ===")
        print(response)
        for acc in response.get("data") or []:
            print(
                f"  {acc.get('accountName')}: "
                f"ref={acc.get('payazaAccountReference')} "
                f"balance={acc.get('accountBalance')}"
            )
    except PayazaAPIError as e:
        print("\n=== LIST SUBACCOUNTS FAILED ===")
        print(e.status_code, e.response)


if __name__ == "__main__":
    acceptable_ids()
    list_requests()
    list_subaccounts()
    # ref = request_user()
    # if ref:
    #     track_request(ref)
