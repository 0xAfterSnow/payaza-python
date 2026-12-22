"""
Payaza Python SDK - Main Client
"""
from __future__ import annotations

import base64
import logging
from typing import Optional

import requests
from requests import Response, Session

from payaza.exceptions import PayazaAPIError, PayazaAuthError, PayazaNetworkError
from payaza.resources.collections import Collections
from payaza.resources.virtual_accounts import VirtualAccounts
from payaza.resources.payouts import Payouts
from payaza.resources.accounts import Accounts
from payaza.resources.transactions import Transactions
from payaza.resources.misc import Misc
from payaza.resources.momo_collections import MomoCollections
from payaza.resources.refunds import Refunds
from payaza.resources.auth_capture import AuthCapture
from payaza.resources.sub_accounts import SubAccounts
from payaza.resources.split_settlements import SplitSettlements
from payaza.resources.eur_accounts import EurAccounts
from payaza.resources.branches import Branches
from payaza.resources.subscriptions import Subscriptions
from payaza.resources.payment_links import PaymentLinks
from payaza.resources.customers import Customers
from payaza.resources.report_preferences import ReportPreferences

logger = logging.getLogger("payaza")

LIVE_BASE_URL = "https://api.payaza.africa"

DEFAULT_TIMEOUT = 30

# Default product id for MoMo / XOF / ZAR / SLE collections only.
DEFAULT_PRODUCT_ID = "app"


class Payaza:
    """
    Payaza API client.

    Usage::

        client = Payaza(api_key="your-api-key")

        # Test environment (sets X-TenantID to "test" on APIs that require it)
        client = Payaza(api_key="your-test-key", sandbox=True)

    Payaza uses a single base URL for both environments
    (``https://api.payaza.africa`` with a fixed ``/live/`` path prefix).
    Test vs live is controlled by your API key and, where required, the
    ``X-TenantID`` header (see :meth:`tenant_headers` / :meth:`product_headers`).

    Args:
        api_key: Your Payaza API key (from the dashboard).
        sandbox: When True, APIs that require ``X-TenantID`` use ``test``;
            otherwise ``live``. Defaults to False.
        timeout: HTTP request timeout in seconds. Defaults to 30.
        session: Optional custom ``requests.Session``.
        payout_secret_key: Optional secret used to set ``X-Payaza-Signature``
            on Initiate A Transfer requests. Payaza must activate the account
            for signed transfers before this header is accepted. The secret is
            not Base64-encoded.
    """

    def __init__(
        self,
        api_key: str,
        *,
        sandbox: bool = False,
        timeout: int = DEFAULT_TIMEOUT,
        session: Optional[Session] = None,
        payout_secret_key: Optional[str] = None,
    ) -> None:
        if not api_key:
            raise ValueError("api_key must not be empty.")

        self.api_key = api_key
        self.sandbox = sandbox
        self.timeout = timeout
        self.payout_secret_key = payout_secret_key
        self.base_url = LIVE_BASE_URL

        self._session = session or requests.Session()
        self._session.headers.update(self._default_headers())

        # Resources
        self.collections = Collections(self)
        self.virtual_accounts = VirtualAccounts(self)
        self.payouts = Payouts(self)
        self.accounts = Accounts(self)
        self.transactions = Transactions(self)
        self.misc = Misc(self)
        self.momo_collections = MomoCollections(self)
        self.refunds = Refunds(self)
        self.auth_capture = AuthCapture(self)
        self.sub_accounts = SubAccounts(self)
        self.split_settlements = SplitSettlements(self)
        self.eur_accounts = EurAccounts(self)
        self.branches = Branches(self)
        self.subscriptions = Subscriptions(self)
        self.payment_links = PaymentLinks(self)
        self.customers = Customers(self)
        self.report_preferences = ReportPreferences(self)

    # ------------------------------------------------------------------
    # Auth / environment headers
    # ------------------------------------------------------------------

    @property
    def tenant_id(self) -> str:
        """``test`` when sandbox=True, otherwise ``live``."""
        return "test" if self.sandbox else "live"

    def _default_headers(self) -> dict:
        """Headers required on every request (Authorization only)."""
        token = base64.b64encode(self.api_key.encode()).decode()
        return {
            "Authorization": f"Payaza {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def tenant_headers(self) -> dict:
        """
        Extra headers for APIs that require ``X-TenantID``.

        Per Payaza docs, this includes Transfers, Account Enquiry,
        Sub-accounts, and MoMo/XOF/ZAR/SLE collections. Not required for
        Card Collections, Apple/Google Pay, Virtual Accounts, or
        Refunds & Chargebacks.
        """
        return {"X-TenantID": self.tenant_id}

    def product_headers(self) -> dict:
        """
        Extra headers for MoMo / XOF / ZAR / SLE collections only.

        These endpoints require both ``X-TenantID`` and ``X-ProductID: app``.
        """
        return {
            "X-TenantID": self.tenant_id,
            "X-ProductID": DEFAULT_PRODUCT_ID,
        }

    # ------------------------------------------------------------------
    # HTTP
    # ------------------------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"

    def _merge_headers(self, headers: Optional[dict] = None) -> dict:
        final = self._default_headers()
        if headers:
            final.update(headers)
        return final

    def _handle_response(self, response: Response) -> dict:
        try:
            data = response.json()
        except ValueError:
            data = {"message": response.text}

        if response.status_code == 401:
            raise PayazaAuthError(
                message=data.get("message", "Unauthorised"),
                status_code=response.status_code,
                response=data,
            )
        if not response.ok:
            raise PayazaAPIError(
                message=data.get("message", f"HTTP {response.status_code}"),
                status_code=response.status_code,
                response=data,
            )
        return data

    def get(self, path: str, params: Optional[dict] = None, headers: Optional[dict] = None) -> dict:
        try:
            resp = self._session.get(
                self._url(path),
                params=params,
                timeout=self.timeout,
                headers=self._merge_headers(headers),
            )
        except requests.exceptions.RequestException as exc:
            raise PayazaNetworkError(str(exc)) from exc
        return self._handle_response(resp)

    def post(
        self,
        path: str,
        payload: Optional[dict] = None,
        headers: Optional[dict] = None,
        *,
        content: Optional[bytes] = None,
    ) -> dict:
        """
        POST ``payload`` as JSON, or ``content`` as the raw body.

        Pass ``content`` when the body must be byte-for-byte identical to a
        signature (transfer ``X-Payaza-Signature``).
        """
        try:
            if content is not None:
                resp = self._session.post(
                    self._url(path),
                    data=content,
                    timeout=self.timeout,
                    headers=self._merge_headers(headers),
                )
            else:
                resp = self._session.post(
                    self._url(path),
                    json=payload or {},
                    timeout=self.timeout,
                    headers=self._merge_headers(headers),
                )
        except requests.exceptions.RequestException as exc:
            raise PayazaNetworkError(str(exc)) from exc
        return self._handle_response(resp)

    def put(self, path: str, payload: Optional[dict] = None, headers: Optional[dict] = None) -> dict:
        try:
            resp = self._session.put(
                self._url(path),
                json=payload or {},
                timeout=self.timeout,
                headers=self._merge_headers(headers),
            )
        except requests.exceptions.RequestException as exc:
            raise PayazaNetworkError(str(exc)) from exc
        return self._handle_response(resp)

    def patch(self, path: str, payload: Optional[dict] = None, headers: Optional[dict] = None) -> dict:
        try:
            resp = self._session.patch(
                self._url(path),
                json=payload or {},
                timeout=self.timeout,
                headers=self._merge_headers(headers),
            )
        except requests.exceptions.RequestException as exc:
            raise PayazaNetworkError(str(exc)) from exc
        return self._handle_response(resp)

    def delete(self, path: str, headers: Optional[dict] = None) -> dict:
        try:
            resp = self._session.delete(
                self._url(path),
                timeout=self.timeout,
                headers=self._merge_headers(headers),
            )
        except requests.exceptions.RequestException as exc:
            raise PayazaNetworkError(str(exc)) from exc
        return self._handle_response(resp)
