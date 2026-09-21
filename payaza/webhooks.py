"""
Payaza webhook signature helpers.

Payaza signs webhook bodies with HMAC-SHA512 and sends the Base64 digest in
the ``x-payaza-signature`` header. The same algorithm signs transfer requests
when an account is activated for the ``X-Payaza-Signature`` header.

The secret key is used as plain text. It is not Base64-encoded.
"""
from __future__ import annotations

import base64
import hmac
import hashlib


def sign_payload(payload: bytes | str, secret_key: str) -> str:
    """
    Return the Base64 HMAC-SHA512 of ``payload`` using ``secret_key``.

    ``payload`` must be the exact bytes that were, or will be, sent on the
    wire. A difference in whitespace changes the signature.
    """
    if not secret_key:
        raise ValueError("secret_key must not be empty.")
    data = payload.encode("utf-8") if isinstance(payload, str) else payload
    digest = hmac.new(secret_key.encode("utf-8"), data, hashlib.sha512).digest()
    return base64.b64encode(digest).decode("ascii")


def verify_signature(payload: bytes | str, signature: str, secret_key: str) -> bool:
    """
    Return True when ``signature`` matches the HMAC-SHA512 of ``payload``.

    Comparison is constant-time. A missing signature returns False.
    """
    if not signature:
        return False
    expected = sign_payload(payload, secret_key)
    return hmac.compare_digest(expected, signature.strip())
