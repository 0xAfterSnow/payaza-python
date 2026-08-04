"""
Example: Fetch Bank Codes for a Currency

Run with:
    python examples/get_bank_codes.py
"""

import os
from dotenv import load_dotenv
from payaza import Payaza, PayazaAPIError

load_dotenv()

api_key = os.getenv("PAYAZA_API_KEY")
if not api_key:
    raise RuntimeError("PAYAZA_API_KEY not set")

client = Payaza(api_key=api_key, sandbox=True)

def fetch_bank_codes(currency):
    try:
        response = client.misc.get_bank_codes(currency)
        print(f"\n=== BANK CODES FOR {currency} ===")
        print(response)

        # Display first few banks if available
        banks = response.get("data", [])
        if banks:
            print(f"\nFound {len(banks)} banks. Sample:")
            for bank in banks[:5]:  # Show first 5
                print(f"  {bank.get('bankName')}: {bank.get('bankCode')}")
    except PayazaAPIError as e:
        print(f"\n=== FETCH FAILED FOR {currency} ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)

if __name__ == "__main__":
    # Test with common currencies
    fetch_bank_codes("NGN")
    fetch_bank_codes("GHS")
    fetch_bank_codes("KES")