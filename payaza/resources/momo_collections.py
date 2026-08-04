"""
Payaza MoMo / XOF / ZAR / SLE Collections API resource.

Collect payments from mobile-money wallets and South African EFT/Capitec.
Requires both ``X-TenantID`` and ``X-ProductID: app`` on every call.
"""
from __future__ import annotations

from typing import Optional

from payaza.resources.base import Resource


class MomoCollections(Resource):
    """Interact with the Payaza MoMo, XOF, ZAR, and SLE collection APIs."""

    # ------------------------------------------------------------------
    # Process Collection
    # ------------------------------------------------------------------

    def process_collection(
        self,
        *,
        amount: float,
        transaction_reference: str,
        customer_bank_code: str,
        currency_code: str,
        customer_phone_number: str,
        country_code: str,
        customer_number: Optional[str] = None,
        transaction_description: Optional[str] = None,
        customer_email: Optional[str] = None,
        customer_first_name: Optional[str] = None,
        customer_last_name: Optional[str] = None,
        redirect_url: Optional[str] = None,
        id_number: Optional[str] = None,
    ) -> dict:
        """
        Initiate a mobile money or ZAR collection.

        Supported currencies include GHS, KES, UGX, TZS, XAF, XOF, LRD, SLE, ZAR.
        Bank/network codes (``customer_bank_code``) differ by country — see the
        official MoMo collection codes sheet in Payaza docs.

        Flow notes:
            - Standard MoMo (GHS/KES/UGX/TZS/XAF/LRD/SLE): customer approves a
              USSD/app prompt; poll status or use webhooks.
            - XOF (CI/BJ): check ``requires_otp`` in the response. If ``True``,
              collect OTP and call :meth:`process_otp`.
            - ZAR: response may include ``payment_completion_url`` — redirect
              the customer. Capitec needs ``id_number``.

        Requires ``X-TenantID`` (test | live) and ``X-ProductID: app``.

        Args:
            amount: Amount to collect.
            transaction_reference: Unique identifier for this transaction.
            customer_bank_code: Network/bank code (e.g. ``SAFKEN``, ``MOMCIV``,
                ``EFTZAR``, ``CPZZAR``).
            currency_code: ISO 4217 currency (GHS, KES, UGX, TZS, XAF, XOF,
                LRD, SLE, ZAR).
            customer_phone_number: Customer contact phone number.
            country_code: ISO 3166-1 alpha-2 country code (e.g. ``KE``, ``GH``,
                ``CI``, ``ZA``).
            customer_number: Mobile-money wallet number to charge (international
                format, no ``+``). Required for most MoMo/XOF flows; often omitted
                for ZAR EFT.
            transaction_description: Optional description.
            customer_email: Optional customer email.
            customer_first_name: Optional first name.
            customer_last_name: Optional last name.
            redirect_url: Redirect after payment (required for Wave XOF / ZAR).
            id_number: South African ID number (Capitec / ``CPZZAR``).

        Returns:
            dict: API response (``response_code``, ``transaction_reference``,
            optional ``requires_otp``, ``payment_token``, ``payment_completion_url``, etc.).
        """
        payload = {
            "amount": amount,
            "transaction_reference": transaction_reference,
            "customer_bank_code": customer_bank_code,
            "currency_code": currency_code,
            "customer_phone_number": customer_phone_number,
            "country_code": country_code,
        }
        if customer_number is not None:
            payload["customer_number"] = customer_number
        if transaction_description is not None:
            payload["transaction_description"] = transaction_description
        if customer_email is not None:
            payload["customer_email"] = customer_email
        if customer_first_name is not None:
            payload["customer_first_name"] = customer_first_name
        if customer_last_name is not None:
            payload["customer_last_name"] = customer_last_name
        if redirect_url is not None:
            payload["redirect_url"] = redirect_url
        if id_number is not None:
            payload["id_number"] = id_number

        return self._client.post(
            "/live/subsidiary/collections/v1/process-collection",
            payload,
            headers=self._client.product_headers(),
        )

    # ------------------------------------------------------------------
    # Transaction Status
    # ------------------------------------------------------------------

    def get_transaction_status(
        self,
        *,
        transaction_reference: str,
        country_code: str,
    ) -> dict:
        """
        Check the status of a MoMo / XOF / ZAR / SLE collection.

        Typical ``transaction_status`` values include ``Initialized`` and
        ``Completed`` (see response ``response_code`` e.g. ``09`` pending,
        ``00`` success).

        Requires ``X-TenantID`` and ``X-ProductID: app``.

        Args:
            transaction_reference: Reference used in :meth:`process_collection`.
            country_code: ISO 3166-1 alpha-2 country code (e.g. ``KE``, ``GH``).

        Returns:
            dict: Status payload including amount, payer details, and dates.
        """
        return self._client.get(
            "/live/subsidiary/collections/v1/check-status",
            params={
                "transaction_reference": transaction_reference,
                "country_code": country_code,
            },
            headers=self._client.product_headers(),
        )

    # ------------------------------------------------------------------
    # XOF Process OTP
    # ------------------------------------------------------------------

    def process_otp(
        self,
        *,
        payment_token: str,
        otp_code: str,
        payee: str,
        payment_method: str,
        transaction_reference: str,
        transaction_channel: str,
        country_code: str,
    ) -> dict:
        """
        Submit the OTP for an XOF (Orange Côte d'Ivoire) collection.

        Call this when :meth:`process_collection` returns ``requires_otp: true``.
        Values for ``payment_token``, ``payee``, ``payment_method``, and
        ``transaction_channel`` come from that response.

        Sandbox: use phone ``2251114462945`` (OTP required) and OTP ``4567``.

        Requires ``X-TenantID`` and ``X-ProductID: app``.

        Args:
            payment_token: Token from the process-collection response.
            otp_code: OTP entered by the customer (test value ``4567``).
            payee: Payee/customer identifier from the process response
                (often includes a leading ``+``).
            payment_method: e.g. ``ORANGE_CI``.
            transaction_reference: Same reference as the collection.
            transaction_channel: e.g. ``MOMCIV``.
            country_code: ``CI`` (or applicable alpha-2 code).

        Returns:
            dict: API response (``response_code``, ``response_message``, etc.).
        """
        payload = {
            "payment_token": payment_token,
            "otp_code": otp_code,
            "payee": payee,
            "payment_method": payment_method,
            "transaction_reference": transaction_reference,
            "transaction_channel": transaction_channel,
            "country_code": country_code,
        }
        return self._client.post(
            "/live/subsidiary/collections/v1/process-otp",
            payload,
            headers=self._client.product_headers(),
        )

    # ------------------------------------------------------------------
    # Sandbox: Test Account Funding
    # ------------------------------------------------------------------

    def fund_test_collection(
        self,
        *,
        transaction_reference: str,
        country_code: str,
    ) -> dict:
        """
        Fund a MoMo collection that was initialized with **test** API keys.

        Sandbox only — completes a test collection so you can exercise status
        queries and webhooks without a real customer approval.

        Requires ``X-TenantID: test`` and ``X-ProductID: app``. Prefer
        ``Payaza(..., sandbox=True)``.

        Args:
            transaction_reference: Reference from :meth:`process_collection`.
            country_code: ISO 3166-1 alpha-2 country code (e.g. ``KE``, ``CI``).

        Returns:
            dict: Funding result (e.g. ``response_code: "00"``).
        """
        payload = {
            "transaction_reference": transaction_reference,
            "country_code": country_code,
        }
        return self._client.post(
            "/live/subsidiary/funding/v1/process-collection",
            payload,
            headers=self._client.product_headers(),
        )
