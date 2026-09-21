"""
Example: Verify a Payaza webhook signature.

Payaza sends ``x-payaza-signature``, an HMAC-SHA512 of the raw body, Base64-encoded.
Hash the raw request body, not a re-serialized dict.

Run with:
    python examples/verify_webhook.py
"""

import os

from dotenv import load_dotenv

from payaza import verify_signature

load_dotenv()

secret_key = os.getenv("PAYAZA_WEBHOOK_SECRET", "")
if not secret_key:
    raise RuntimeError("PAYAZA_WEBHOOK_SECRET not set")

# In a real handler, read the raw body before parsing JSON.
raw_body = b'{"transaction_reference":"PTSA1220246261518348000","transaction_status":"NIP_SUCCESS"}'
signature = os.getenv("PAYAZA_WEBHOOK_SIGNATURE", "")

if verify_signature(raw_body, signature, secret_key):
    print("signature matched")
else:
    print("signature mismatch")
