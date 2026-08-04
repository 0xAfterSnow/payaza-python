"""
Payaza Auth / Capture / Void API resource.

Pre-authorize a card hold, capture funds later, or void the authorization.
These endpoints use Authorization only (same pattern as card collections —
``X-TenantID`` / ``X-ProductID`` are not required).
"""
from __future__ import annotations

from typing import Optional

from payaza.resources.base import Resource


class AuthCapture(Resource):
    """Interact with the Payaza Auth-Capture-Void card APIs."""

    # ------------------------------------------------------------------
    # Authorize
    # ------------------------------------------------------------------

    def authorize(
        self,
        *,
        authorization_reference: str,
        amount: float,
        currency: str,
        customer_email: str,
        customer_name: str,
        card_number: Optional[str] = None,
        card_expiry_month: Optional[str] = None,
        card_expiry_year: Optional[str] = None,
        card_cvv: Optional[str] = None,
        card_token: Optional[str] = None,
        order_reference: Optional[str] = None,
        merchant_reference: Optional[str] = None,
        expire_in_days: Optional[int] = None,
        authorization_webhook_url: Optional[str] = None,
        authorization_redirect_url: Optional[str] = None,
    ) -> dict:
        """
        Authorize (hold) funds on a card without capturing immediately.

        Provide either full card details (``card_number``, expiry, CVV) or a
        ``card_token`` from tokenization. If 3DS is required, the response
        includes ``do3dsAuth: true`` and ``threeDsHtml`` / ``threeDsUrl``.

        Args:
            authorization_reference: Unique reference for this authorization.
            amount: Amount to hold.
            currency: ISO 4217 currency code (e.g. ``NGN``).
            customer_email: Customer email address.
            customer_name: Customer full name.
            card_number: Card number (if not using a token).
            card_expiry_month: Expiry month, e.g. ``"12"``.
            card_expiry_year: Expiry year, e.g. ``"2025"``.
            card_cvv: Card CVV.
            card_token: Token reference from card tokenization (alternative to raw card).
            order_reference: Optional order identifier.
            merchant_reference: Optional merchant reference.
            expire_in_days: How long the hold remains valid (days).
            authorization_webhook_url: Webhook for authorization outcome.
            authorization_redirect_url: Redirect after 3DS / completion.

        Returns:
            dict: Authorization result (``status`` AUTHORIZED / PENDING / DECLINED,
            optional 3DS fields, ``authorization_code``, ``expires_at``, etc.).
        """
        payload: dict = {
            "authorization_reference": authorization_reference,
            "amount": amount,
            "currency": currency,
            "customer_email": customer_email,
            "customer_name": customer_name,
        }
        if card_number is not None:
            payload["card_number"] = card_number
        if card_expiry_month is not None:
            payload["card_expiry_month"] = card_expiry_month
        if card_expiry_year is not None:
            payload["card_expiry_year"] = card_expiry_year
        if card_cvv is not None:
            payload["card_cvv"] = card_cvv
        if card_token is not None:
            payload["card_token"] = card_token
        if order_reference is not None:
            payload["order_reference"] = order_reference
        if merchant_reference is not None:
            payload["merchant_reference"] = merchant_reference
        if expire_in_days is not None:
            payload["expire_in_days"] = expire_in_days
        if authorization_webhook_url is not None:
            payload["authorization_webhook_url"] = authorization_webhook_url
        if authorization_redirect_url is not None:
            payload["authorization_redirect_url"] = authorization_redirect_url

        return self._client.post("/live/card/auth_capture/authorize", payload)

    # ------------------------------------------------------------------
    # Capture
    # ------------------------------------------------------------------

    def capture(
        self,
        *,
        authorization_reference: str,
        capture_reference: str,
    ) -> dict:
        """
        Capture a previously authorized transaction (settle the hold).

        Args:
            authorization_reference: Reference from :meth:`authorize`.
            capture_reference: Unique merchant reference for this capture.

        Returns:
            dict: Capture result (status, amounts, codes, or error fields).
        """
        payload = {
            "authorization_reference": authorization_reference,
            "capture_reference": capture_reference,
        }
        return self._client.post("/live/card/auth_capture/capture", payload)

    # ------------------------------------------------------------------
    # Void
    # ------------------------------------------------------------------

    def void(
        self,
        *,
        authorization_reference: str,
        void_reference: str,
        void_reason: Optional[str] = None,
    ) -> dict:
        """
        Void a fully authorized (not yet captured) transaction.

        Captured or partially captured authorizations cannot be voided —
        use the refunds API instead.

        Args:
            authorization_reference: Reference from :meth:`authorize`.
            void_reference: Unique merchant reference for this void.
            void_reason: Optional reason (e.g. customer cancellation).

        Returns:
            dict: Void result (``status: VOIDED``, amounts, etc.).
        """
        payload: dict = {
            "authorization_reference": authorization_reference,
            "void_reference": void_reference,
        }
        if void_reason is not None:
            payload["void_reason"] = void_reason

        return self._client.post("/live/card/auth_capture/void", payload)

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_authorization(self, authorization_reference: str) -> dict:
        """
        Retrieve a single authorization by its reference.

        Args:
            authorization_reference: Authorization reference from :meth:`authorize`.

        Returns:
            dict: Authorization details (status, amounts remaining, card last4, etc.).
        """
        path = f"/live/card/auth_capture/authorize/{authorization_reference}"
        return self._client.get(path)

    def list_authorizations(
        self,
        *,
        status: Optional[str] = None,
        page: Optional[int] = None,
        size: Optional[int] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> dict:
        """
        List authorizations for the merchant with optional filters.

        Args:
            status: Filter by status (e.g. ``AUTHORIZED``, ``PENDING``, ``FAILED``).
            page: Page number for pagination.
            size: Page size.
            from_date: Start of range (``yyyy-MM-dd HH:mm:ss`` or ISO-8601 per API).
            to_date: End of range.

        Returns:
            dict: ``authorizations`` list plus pagination metadata.
        """
        params: dict = {}
        if status is not None:
            params["status"] = status
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if from_date is not None:
            params["from_date"] = from_date
        if to_date is not None:
            params["to_date"] = to_date

        return self._client.get(
            "/live/card/auth_capture/authorize",
            params=params or None,
        )
