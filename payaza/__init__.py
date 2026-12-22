"""
Payaza Python SDK
~~~~~~~~~~~~~~~~~

An unofficial Python client library for the Payaza Africa API.

Full documentation: https://docs.payaza.africa
"""

from payaza.client import Payaza
from payaza.exceptions import (
    PayazaAPIError,
    PayazaAuthError,
    PayazaError,
    PayazaNetworkError,
    PayazaValidationError,
)
from payaza.webhooks import sign_payload, verify_signature

__version__ = "1.1.0"
__all__ = [
    "Payaza",
    "PayazaError",
    "PayazaAPIError",
    "PayazaAuthError",
    "PayazaNetworkError",
    "PayazaValidationError",
    "sign_payload",
    "verify_signature",
]