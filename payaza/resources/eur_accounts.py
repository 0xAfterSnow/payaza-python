"""
Payaza EUR Accounts API resource.

Request and manage EUR corporate/user subaccounts for EUR transfers.
Requires ``X-TenantID`` (test | live).

.. deprecated:: 1.1.0
    These endpoints are no longer in the public Payaza API reference.
    For EUR (and USD/GBP) accounts use ``client.customers`` (vIBAN API).
"""
from __future__ import annotations

from typing import List, Optional

from payaza.resources.base import Resource, deprecated

_REASON = (
    "the EUR Accounts endpoints are no longer in the public Payaza API reference. "
    "Use client.customers (vIBAN API) for EUR, USD and GBP accounts."
)


class EurAccounts(Resource):
    """Interact with the Payaza EUR Accounts APIs."""

    # ------------------------------------------------------------------
    # Acceptable IDs
    # ------------------------------------------------------------------

    @deprecated(_REASON)
    def list_acceptable_ids(self) -> dict:
        """
        List acceptable ID and proof-of-address document types by country.

        Use this before submitting a EUR user/corporate subaccount request.

        Returns:
            dict: Countries with accepted ID and POA document flags.
        """
        return self._client.get(
            "/live/payaza-account/api/v1/euro/acceptable-ids",
            headers=self._client.tenant_headers(),
        )

    # ------------------------------------------------------------------
    # Request EUR subaccounts
    # ------------------------------------------------------------------

    @deprecated(_REASON)
    def request_user_subaccount(
        self,
        *,
        country: str,
        purpose: str,
        main_account_payaza_reference: str,
        id_file: str,
        id_type: str,
        poa_file: str,
        first_name: str,
        last_name: str,
        consent: bool = True,
        currency: str = "EUR",
        category: str = "SUB_ACCOUNT",
        account_type: str = "user",
        poa_type: Optional[str] = None,
        id_file_back: Optional[str] = None,
    ) -> dict:
        """
        Request a personal (user) EUR subaccount.

        Document URLs must be publicly accessible. Check
        :meth:`list_acceptable_ids` for valid ``id_type`` / ``poa_type`` values.

        Args:
            country: 2-letter ISO country code (e.g. ``US``, ``FR``).
            purpose: Purpose for opening the account.
            main_account_payaza_reference: Main Payaza account reference.
            id_file: URL to ID document.
            id_type: e.g. ``passport``, ``identityCard``.
            poa_file: URL to proof-of-address document.
            first_name: User first name.
            last_name: User last name.
            consent: Consent flag (default True).
            currency: Currency code (default ``EUR``).
            category: Account category (default ``SUB_ACCOUNT``).
            account_type: Must be ``user`` for this method.
            poa_type: e.g. ``utilityBill``, ``bankStatement``.
            id_file_back: Optional URL for back of ID.

        Returns:
            dict: Includes ``creationReference`` for status tracking.
        """
        payload = {
            "country": country,
            "currency": currency,
            "category": category,
            "purpose": purpose,
            "consent": consent,
            "account_type": account_type,
            "main_account_payaza_reference": main_account_payaza_reference,
            "id_file": id_file,
            "id_type": id_type,
            "poa_file": poa_file,
            "first_name": first_name,
            "last_name": last_name,
        }
        if poa_type is not None:
            payload["poa_type"] = poa_type
        if id_file_back is not None:
            payload["id_file_back"] = id_file_back

        return self._client.post(
            "/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
            payload,
            headers=self._client.tenant_headers(),
        )

    @deprecated(_REASON)
    def request_corporate_subaccount(
        self,
        *,
        country: str,
        purpose: str,
        company_name: str,
        main_account_payaza_reference: str,
        certificate_of_incorporation: str,
        directors: List[dict],
        consent: bool = True,
        currency: str = "EUR",
        category: str = "SUB_ACCOUNT",
        account_type: str = "corporate",
        mermat: Optional[str] = None,
        shareholders: Optional[List[dict]] = None,
    ) -> dict:
        """
        Request a corporate EUR subaccount.

        Each director (and optional shareholder) dict should include:
        ``id_file``, ``id_type``, ``poa_file``, ``poa_type`` (and optionally
        ``id_file_back``).

        Args:
            country: 2-letter ISO country code.
            purpose: Purpose for opening the account.
            company_name: Registered company name.
            main_account_payaza_reference: Main Payaza account reference.
            certificate_of_incorporation: URL to certificate of incorporation.
            directors: List of director KYC document objects (required).
            consent: Consent flag (default True).
            currency: Currency code (default ``EUR``).
            category: Account category (default ``SUB_ACCOUNT``).
            account_type: Must be ``corporate`` for this method.
            mermat: Optional URL to memorandum & articles.
            shareholders: Optional list of shareholder KYC objects.

        Returns:
            dict: Includes ``creationReference`` for status tracking.
        """
        payload = {
            "country": country,
            "purpose": purpose,
            "currency": currency,
            "category": category,
            "account_type": account_type,
            "company_name": company_name,
            "main_account_payaza_reference": main_account_payaza_reference,
            "certificate_of_incorporation": certificate_of_incorporation,
            "consent": consent,
            "directors": directors,
        }
        if mermat is not None:
            payload["mermat"] = mermat
        if shareholders is not None:
            payload["shareholders"] = shareholders

        return self._client.post(
            "/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
            payload,
            headers=self._client.tenant_headers(),
        )

    # ------------------------------------------------------------------
    # Request status
    # ------------------------------------------------------------------

    @deprecated(_REASON)
    def list_requests(self, *, category: str = "SUB_ACCOUNT") -> dict:
        """
        List EUR account requests for the merchant.

        Args:
            category: Request category filter (default ``SUB_ACCOUNT``).

        Returns:
            dict: List of corporate/user requests with status and documents.
        """
        return self._client.get(
            "/live/payaza-account/api/v1/subaccounts/merchant/euro/request",
            params={"category": category},
            headers=self._client.tenant_headers(),
        )

    @deprecated(_REASON)
    def get_request(self, creation_reference: str) -> dict:
        """
        Get a single EUR account request by creation reference.

        Args:
            creation_reference: ``creationReference`` from the request response.

        Returns:
            dict: Full request details (status, KYC, account type, etc.).
        """
        path = f"/live/payaza-account/api/v1/euro/account/{creation_reference}"
        return self._client.get(path, headers=self._client.tenant_headers())

    # ------------------------------------------------------------------
    # Active EUR subaccounts
    # ------------------------------------------------------------------

    @deprecated(_REASON)
    def list_subaccounts(
        self,
        *,
        page_size: int,
        page_number: int,
        currency: str = "EUR",
        search_phrase: Optional[str] = None,
    ) -> dict:
        """
        Fetch EUR subaccounts already created under your Payaza account.

        Args:
            page_size: Records per page.
            page_number: Page number.
            currency: Currency filter (default ``EUR``).
            search_phrase: Optional search term.

        Returns:
            dict: Subaccounts with balances, references, and virtual accounts.
        """
        payload = {
            "pageSize": page_size,
            "pageNumber": page_number,
            "currency": currency,
        }
        if search_phrase is not None:
            payload["searchPhrase"] = search_phrase

        return self._client.post(
            "/live/payaza-account/api/v1/subaccounts/merchant/enquiry/business",
            payload,
            headers=self._client.tenant_headers(),
        )
