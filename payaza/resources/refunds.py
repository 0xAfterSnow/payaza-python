"""
Payaza Refunds and Chargebacks API resource.

Initiate card refunds, browse refund history, and manage chargeback disputes.
``X-TenantID`` and ``X-ProductID`` are not required for these endpoints.
"""
from __future__ import annotations

from typing import Optional, Union

from payaza.resources.base import Resource


class Refunds(Resource):
    """Interact with the Payaza Refunds and Chargebacks APIs."""

    # ------------------------------------------------------------------
    # Refunds
    # ------------------------------------------------------------------

    def initiate_refund(
        self,
        *,
        transaction_reference: str,
        refund_amount: float,
        refund_reason: Optional[str] = None,
    ) -> dict:
        """
        Initiate a refund for a completed card transaction.

        After success, the response ``data.refund_transaction_reference`` can be
        passed to :meth:`payaza.resources.collections.Collections.check_refund_status`.

        ``X-TenantID`` is not required for Refunds & Chargebacks.

        Args:
            transaction_reference: Reference of the original payment to refund.
            refund_amount: Amount to refund (partial or full).
            refund_reason: Optional reason for the refund.

        Returns:
            dict: API response with refund status and references.
        """
        payload: dict = {
            "transaction_reference": transaction_reference,
            "refund_amount": refund_amount,
        }
        if refund_reason is not None:
            payload["refund_reason"] = refund_reason

        return self._client.post(
            "/live/refund-chargeback/refund/merchant/api/refund",
            payload,
        )

    def fetch_refund_history(
        self,
        *,
        page: int,
        size: int,
        refund_status: str,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        currency: Optional[str] = None,
        refund_reference: Optional[str] = None,
    ) -> dict:
        """
        Fetch paginated refund history for card transactions.

        Args:
            page: Page number (required by the API).
            size: Number of records per page (required).
            refund_status: Filter status — typically ``"Success"`` or ``"Initialized"``.
            from_date: Optional start date (``YYYY-MM-DD``).
            to_date: Optional end date (``YYYY-MM-DD``).
            currency: Optional ISO 4217 currency code (e.g. ``NGN``, ``USD``).
            refund_reference: Optional specific refund reference filter.

        Returns:
            dict: Paginated refund history (``data.content``, etc.).
        """
        params: dict = {
            "page": page,
            "size": size,
            "refund_status": refund_status,
        }
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date
        if currency is not None:
            params["currency"] = currency
        if refund_reference is not None:
            params["refund_reference"] = refund_reference

        return self._client.get(
            "/live/refund-chargeback/refund/merchant/api/refund_history",
            params=params,
        )

    # ------------------------------------------------------------------
    # Chargebacks
    # ------------------------------------------------------------------

    def list_chargeback_requests(
        self,
        *,
        page: Union[int, str],
        size: int,
        transaction_reference: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> dict:
        """
        Fetch chargeback requests directed at your Payaza account.

        Use the chargeback ``id`` from the response when accepting or rejecting.

        Args:
            page: Page number (required).
            size: Records per page (required).
            transaction_reference: Optional filter by original payment reference.
            from_date: Optional start date (``YYYY-MM-DD``).
            to_date: Optional end date (``YYYY-MM-DD``).

        Returns:
            dict: Paginated chargeback requests.
        """
        params: dict = {
            "page": page,
            "size": size,
        }
        if transaction_reference is not None:
            params["transaction_reference"] = transaction_reference
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date

        return self._client.get(
            "/live/refund-chargeback/chargeback/merchant/api/chargeback_requests",
            params=params,
        )

    def accept_or_reject_chargeback(
        self,
        *,
        action: str,
        chargeback_fk: int,
        evidence_url: str,
        comment: Optional[str] = None,
    ) -> dict:
        """
        Accept or reject a chargeback request.

        Args:
            action: ``"accept"`` or ``"reject"``.
            chargeback_fk: Chargeback ID from :meth:`list_chargeback_requests`.
            evidence_url: Publicly accessible URL for evidence (required by API).
            comment: Optional note about the decision.

        Returns:
            dict: API response confirming accept/reject.
        """
        payload: dict = {
            "action": action,
            "chargeback_fk": chargeback_fk,
            "evidence_url": evidence_url,
        }
        if comment is not None:
            payload["comment"] = comment

        return self._client.post(
            "/live/refund-chargeback/chargeback/merchant/api/accept_reject_chargeback",
            payload,
        )

    def fetch_chargeback_history(
        self,
        *,
        page: Union[int, str],
        size: int,
        transaction_reference: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> dict:
        """
        Fetch chargeback transaction history for your merchant account.

        Args:
            page: Page number (required).
            size: Records per page (required).
            transaction_reference: Optional filter by transaction reference.
            from_date: Optional start date (``YYYY-MM-DD``).
            to_date: Optional end date (``YYYY-MM-DD``).

        Returns:
            dict: Paginated chargeback history.
        """
        params: dict = {
            "page": page,
            "size": size,
        }
        if transaction_reference is not None:
            params["transaction_reference"] = transaction_reference
        if from_date is not None:
            params["from"] = from_date
        if to_date is not None:
            params["to"] = to_date

        return self._client.get(
            "/live/refund-chargeback/chargeback/merchant/api/chargeback_transaction_history",
            params=params,
        )
