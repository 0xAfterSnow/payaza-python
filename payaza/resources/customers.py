"""
Payaza vIBAN (Customer) API resource.

Register your end customers for KYC and provision USD, GBP and EUR
virtual bank accounts (vIBANs) for them.

Requirements (per Payaza docs):

- Your server IP must be whitelisted on the Payaza dashboard.
- Every request sends ``X-TenantID`` (``test`` / ``live``).
- ``customer_reference`` must be 16–64 characters of letters, digits,
  ``.``, ``_``, ``:`` or ``-``.
- ``POST`` requests send an ``Idempotency-Key``.
- GBP/EUR accounts are not created outside production.
"""
from __future__ import annotations

import re
import uuid
from typing import Any, List, Optional

from payaza.resources.base import Resource

_PATH = "/live/payaza-account/api/v1/mainaccounts/merchant/customer"

# Enforced by Payaza: "customer_reference must contain 16 to 64 letters,
# digits, '.', '_', ':' or '-'".
_REFERENCE_RE = re.compile(r"^[A-Za-z0-9._:\-]{16,64}$")


def _check_reference(customer_reference: str) -> None:
    if not _REFERENCE_RE.match(customer_reference):
        raise ValueError(
            "customer_reference must be 16 to 64 characters of letters, "
            "digits, '.', '_', ':' or '-'"
        )


class Customers(Resource):
    """Interact with the Payaza vIBAN (Customer) API."""

    def _headers(self) -> dict:
        return self._client.tenant_headers()

    def create_or_update(
        self,
        *,
        customer_reference: str,
        type: str,
        email: str,
        phone: str,
        country_code: str,
        address: dict,
        identifications: List[dict],
        documents: List[dict],
        individual: Optional[dict] = None,
        business: Optional[dict] = None,
        account: Optional[List[str]] = None,
        idempotency_key: Optional[str] = None,
    ) -> dict:
        """
        Register a customer and request virtual accounts, or update one.

        Sending an existing ``customer_reference`` updates that customer
        instead of creating a new one. Use this to send missing details when
        the customer's status is ``ACTION_REQUIRED`` (see ``requirements[]``
        in the response).

        Args:
            customer_reference: Your unique reference for the customer,
                16–64 characters of letters, digits, ``.``, ``_``, ``:`` or ``-``.
            type: ``"individual"`` or ``"business"``.
            email: Customer email.
            phone: Phone number in E.164 format (e.g. ``"+2348012345679"``).
            country_code: ISO 3166-1 alpha-2 country code (e.g. ``"NG"``).
            address: ``street``, ``city``, ``subdivision``, ``postal_code``,
                ``country_code`` (all required) and optional ``street2``.
            identifications: ID records, each with ``type``, ``number``,
                ``issuing_country`` and, where applicable, ``issued_on`` /
                ``expires_on`` (``YYYY-MM-DD``). Payaza documents ``PASSPORT``
                and ``TIN`` as types; other values (e.g. ``BVN``) are rejected
                with ``identifications[0].type is not supported``.
            documents: KYC documents, each with ``type`` (e.g.
                ``IDENTITY_DOCUMENT``), ``url`` (public HTTPS) and ``side``
                (``FRONT``/``BACK``) for two-sided IDs. Payaza downloads each
                file during the request; an unreachable URL fails with
                ``DOCUMENT_UNAVAILABLE``.
            individual: For individuals: ``first_name``, ``last_name``,
                ``date_of_birth`` (``YYYY-MM-DD``) and optional ``middle_name``.
            business: For businesses: the business details object.
            account: Currencies to provision, e.g. ``["USD", "EUR"]``.
            idempotency_key: Unique key for this request. Pass your own and
                reuse it when retrying so Payaza does not process the request
                twice. A random key is generated if omitted.

        Returns:
            dict: API response. Store ``data.id`` and ``customer_reference``.

        Raises:
            ValueError: If ``customer_reference`` has an invalid format.
        """
        _check_reference(customer_reference)
        payload: dict[str, Any] = {
            "customer_reference": customer_reference,
            "type": type,
            "email": email,
            "phone": phone,
            "country_code": country_code,
            "address": address,
            "identifications": identifications,
            "documents": documents,
        }
        if individual is not None:
            payload["individual"] = individual
        if business is not None:
            payload["business"] = business
        if account is not None:
            payload["account"] = account

        headers = self._headers()
        headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
        return self._client.post(_PATH, payload, headers=headers)

    def get(self, customer_reference: str) -> dict:
        """
        Get a customer, their verification status and their virtual accounts.

        Args:
            customer_reference: The reference used when creating the customer.

        Returns:
            dict: Customer details, including account payment instructions.
        """
        _check_reference(customer_reference)
        return self._client.get(
            _PATH,
            params={"operation": "GET", "customer_reference": customer_reference},
            headers=self._headers(),
        )

    def list(self, *, page_number: int = 0, page_size: int = 20) -> dict:
        """
        List customers, paginated.

        Args:
            page_number: Page to fetch (zero-based in Payaza's examples).
            page_size: Records per page.

        Returns:
            dict: Paginated list of customers.
        """
        return self._client.get(
            _PATH,
            params={"operation": "LIST", "page_number": page_number, "page_size": page_size},
            headers=self._headers(),
        )
