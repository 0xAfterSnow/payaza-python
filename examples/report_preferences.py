"""
Example: Set and read automated transaction report preferences

Run with:
    python examples/report_preferences.py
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
        print("\n=== SET ===")
        print(
            client.report_preferences.set(
                include_collections=True,
                include_payouts=True,
                frequency="WEEKLY",
                file_format="CSV",
                recipients=["finance@example.com"],
                enabled=True,
            )
        )
        print("\n=== GET ===")
        print(client.report_preferences.get())
    except PayazaAPIError as e:
        print("\n=== FAILED ===")
        print("Status Code:", e.status_code)
        print("Response:", e.response)
