"""
Payaza Virtual Accounts API resource.

Virtual accounts (static and dynamic) let you generate unique account
numbers to receive payments without a checkout page.
"""
from __future__ import annotations

from typing import Optional, Union

from payaza.resources.base import Resource


def _api_str(value: Union[str, int, float, bool]) -> str:
    """Payaza virtual-account fields are documented as strings, including flags and amounts."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


class VirtualAccounts(Resource):
    """Interact with the Payaza Virtual Accounts API."""

    # ------------------------------------------------------------------
    # Virtual Account Management
    # ------------------------------------------------------------------

    # Create Dynamic Virtual Account
    def create_dynamic_virtual_account(
        self,
        *,
        account_name: str,
        account_type: str = "Dynamic",
        bank_code: str,
        account_reference: str,
        customer_first_name: str,
        customer_last_name: str,
        customer_email: str,
        transaction_amount: float,
        customer_phone_number: Optional[str] = None,
        bvn: Optional[str] = None,
        has_amount_validation: Optional[bool] = None,
        transaction_description: Optional[str] = None,
        expires_in_minutes: Optional[int] = None,
    ) -> dict:
        """
        Create a dynamic virtual account (valid for 30 minutes by default).

        Args:
            account_name: The name assigned to the account being created.
            account_type: Type of virtual account. Defaults to ``"Dynamic"``.
            bank_code: The code of the bank providing the virtual account.
                Supported banks:
                - ``"1067"`` for 78 FINANCE COMPANY LIMITED
                - ``"117"`` for FIDELITY BANK LIMITED
                - ``"140"`` for GLOBUS BANK LIMITED
                - ``"1241"`` for FBNBank Ghana Limited (GHS).
            account_reference: Unique identifier for the transaction.
            customer_first_name: First name of the customer.
            customer_last_name: Last name of the customer.
            customer_email: Email address of the customer.
            customer_phone_number: Phone number of the customer (optional).
            transaction_amount: The amount to be paid. Sent as a string (see 1.0.0 notes).
            bvn: Bank Verification Number (BVN) of the customer (optional).
            has_amount_validation: Enable control over amount validation
                (underpayment/overpayment). Only available for GLOBUS BANK LIMITED
                and 78 FINANCE COMPANY LIMITED (optional). Sent as ``"true"`` or ``"false"``.
            transaction_description: Description or narration of the transaction (optional).
            expires_in_minutes: Number of minutes for which the virtual account will be valid.
                Minimum: 15, Maximum: 480. Only available for 78 FINANCE COMPANY LIMITED.
                Defaults to 30 if not provided. Sent as a string.

        Returns:
            dict: API response containing the virtual account details.
        """
        payload = {
            "account_name": account_name,
            "account_type": account_type,
            "bank_code": bank_code,
            "account_reference": account_reference,
            "customer_first_name": customer_first_name,
            "customer_last_name": customer_last_name,
            "customer_email": customer_email,
            "transaction_amount": _api_str(transaction_amount),
        }
        if customer_phone_number is not None:
            payload["customer_phone_number"] = customer_phone_number
        if bvn is not None:
            payload["bvn"] = bvn
        if has_amount_validation is not None:
            payload["has_amount_validation"] = _api_str(has_amount_validation)
        if transaction_description is not None:
            payload["transaction_description"] = transaction_description
        if expires_in_minutes is not None:
            payload["expires_in_minutes"] = _api_str(expires_in_minutes)

        return self._client.post(
            "/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
            payload,
        )

    # Create static virtual account 
    def create_static_virtual_account(
        self,
        *,
        account_name: str,
        account_type: str = "Static",
        bank_code: str,
        account_reference: str,
        customer_first_name: str,
        customer_last_name: str,
        customer_email: str,
        bvn: Optional[str] = None,
        bvn_validated: Optional[bool] = None,
        customer_phone_number: Optional[str] = None,
    ) -> dict:
        """
        Create a static (reserved) virtual account.

        Static virtual accounts are permanently assigned to a customer and
        can receive multiple payments.

        NGN banks require ``bvn`` and ``bvn_validated``. GHS accounts
        (FBNBank Ghana, ``bank_code="1241"``) do not need a BVN.
        For KES use :meth:`create_kes_static_virtual_account`.

        Args:
            account_name: The name assigned to the account being created.
            account_type: Type of virtual account. Defaults to ``"Static"``.
            bank_code: The code of the bank providing the virtual account.
                Supported banks:
                - ``"1067"`` for 78 FINANCE COMPANY LIMITED
                - ``"117"`` for FIDELITY BANK LIMITED
                - ``"140"`` for GLOBUS BANK LIMITED
                - ``"1241"`` for FBNBank Ghana Limited (GHS).
            account_reference: Unique identifier for the account.
            customer_first_name: First name of the customer.
            customer_last_name: Last name of the customer.
            customer_email: Email address of the customer.
            bvn: Bank Verification Number. Required for NGN banks, not for GHS.
            bvn_validated: Whether the merchant has validated the BVN.
                Required for NGN banks, not for GHS.
            customer_phone_number: Phone number of the customer (optional).

        Returns:
            dict: API response containing the static virtual account details.
        """
        payload = {
            "account_name": account_name,
            "account_type": account_type,
            "bank_code": bank_code,
            "account_reference": account_reference,
            "customer_first_name": customer_first_name,
            "customer_last_name": customer_last_name,
            "customer_email": customer_email,
        }
        if bvn is not None:
            payload["bvn"] = bvn
        if bvn_validated is not None:
            payload["bvn_validated"] = bvn_validated
        if customer_phone_number is not None:
            payload["customer_phone_number"] = customer_phone_number

        return self._client.post(
            "/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
            payload,
        )

    # Create KES static virtual account
    def create_kes_static_virtual_account(
        self,
        *,
        account_name: str,
        account_reference: str,
        bank_code: str = "1678",
    ) -> dict:
        """
        Request a KES static virtual account (Choice Microfinance Bank Kenya).

        KES accounts are not created immediately and Payaza sends no webhook
        when they are ready. Poll :meth:`get_kes_virtual_account_status` with
        the same ``account_reference`` to get the account details. Customers
        can pay in by bank transfer or M-Pesa. No BVN or customer details are
        needed.

        Args:
            account_name: The name assigned to the account. Payaza prefixes it
                with ``PAYAZA AFRICA LIMITED_``.
            account_reference: Your unique reference for the account. Keep it:
                you need it to fetch the account details.
            bank_code: Defaults to ``"1678"`` (the only KES provider).

        Returns:
            dict: API response acknowledging the creation request.
        """
        payload = {
            "account_name": account_name,
            "account_type": "Static",
            "bank_code": bank_code,
            "currency": "KES",
            "account_reference": account_reference,
        }
        return self._client.post(
            "/live/merchant-collection/merchant/virtual_account/generate_virtual_account",
            payload,
        )

    def get_kes_virtual_account_status(self, account_reference: str) -> dict:
        """
        Get a KES virtual account's creation status and details.

        Call this after :meth:`create_kes_static_virtual_account`, using the
        ``account_reference`` you sent there. Once ``account_status`` is
        ``Active`` the response includes the account number.

        Args:
            account_reference: The reference sent when the account was created.

        Returns:
            dict: API response with the account status and details.
        """
        path = f"/live/merchant-collection/merchant/virtual_account/status/{account_reference}"
        return self._client.get(path)

    # Get virtual account status
    def get_virtual_account_status(self, virtual_account_number: str) -> dict:
        """
        Retrieve the status of a static virtual account using its account number.

        This endpoint works only for static (reserved) virtual accounts.

        Args:
            virtual_account_number: The virtual account number to query.

        Returns:
            dict: API response containing the account status and details.
        """
        path = f"/live/merchant-collection/merchant/virtual_account/detail/virtual_account/{virtual_account_number}"
        return self._client.get(path)

    # ------------------------------------------------------------------
    # Transaction Status (Virtual Account collections)
    # ------------------------------------------------------------------

    def get_transaction_status(self, transaction_reference: str) -> dict:
        """
        Check the status of a virtual-account collection using its transaction reference.

        Typical ``transaction_status`` values:
            - ``Initialized``: Awaiting customer payment.
            - ``Completed``: Payment successful.
            - ``Failed``: Payment failed.

        ``X-TenantID`` is not required for Virtual Account APIs.

        Args:
            transaction_reference: The unique reference for the VA transaction
                (e.g. the reference used when creating a dynamic VA, or returned
                by the collection).

        Returns:
            dict: API response with transaction details (amount, status, sender, etc.).
        """
        return self._client.get(
            "/live/merchant-collection/transfer_notification_controller/transaction-query",
            params={"transaction_reference": transaction_reference},
        )

    def get_transaction_status_by_merchant_reference(self, merchant_reference: str) -> dict:
        """
        Check transaction status using the merchant reference.

        Works for virtual-account collections and other collection channels that
        use a merchant-supplied reference (e.g. checkout / payment page).

        Status meanings:
            - ``Initialized``: Transaction in progress.
            - ``Completed``: Successful.
            - ``Failed``: Failed.

        ``X-TenantID`` is not required for this endpoint.

        Args:
            merchant_reference: The merchant-generated reference for the transaction.

        Returns:
            dict: API response with transaction details.
        """
        return self._client.get(
            "/live/merchant-collection/transfer_notification_controller/merchant/transaction-query",
            params={"merchant_reference": merchant_reference},
        )

    # ------------------------------------------------------------------
    # Sandbox: Fund Test Virtual Account
    # ------------------------------------------------------------------

    def fund_test_virtual_account(
        self,
        *,
        account_name: str,
        account_number: str,
        transaction_amount: Union[float, int, str],
        currency: str = "NGN",
        source_account_number: str,
        source_account_name: str,
        source_bank_name: str,
        initiation_transaction_reference: Optional[str] = None,
    ) -> dict:
        """
        Simulate funding a virtual account in the **sandbox** environment only.

        Use this after creating a test dynamic or static VA so you can exercise
        webhooks and status queries without a real bank transfer.

        For **dynamic** virtual accounts, pass ``initiation_transaction_reference``
        (the same reference used when the VA was created). For **static/reserved**
        accounts, omit it or leave it empty.

        ``X-TenantID`` is not required. This API is for sandbox collections only.

        Args:
            account_name: Name assigned to the virtual account.
            account_number: The virtual account number to fund.
            transaction_amount: Amount to credit (sent as a string to the API).
            currency: Currency code. Defaults to ``"NGN"``.
            source_account_number: Simulated payer account number.
            source_account_name: Simulated payer account name.
            source_bank_name: Simulated payer bank name.
            initiation_transaction_reference: Required for dynamic VAs; empty for reserved.

        Returns:
            dict: API response confirming the payment notification.
        """
        payload = {
            "account_name": account_name,
            "account_number": account_number,
            "transaction_amount": str(transaction_amount),
            "currency": currency,
            "source_account_number": source_account_number,
            "source_account_name": source_account_name,
            "source_bank_name": source_bank_name,
        }
        if initiation_transaction_reference is not None:
            payload["initiation_transaction_reference"] = initiation_transaction_reference

        return self._client.post(
            "/live/merchant-collection/payaza/virtual_account/fund_test_virtual_account",
            payload,
        )