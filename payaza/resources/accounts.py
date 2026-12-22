"""
Payaza Accounts API resource.

Accounts let you view your Payaza account details and run name enquiry.
"""
from __future__ import annotations

from payaza.resources.base import Resource


class Accounts(Resource):
    """Interact with the Payaza Accounts API."""

    # ------------------------------------------------------------------
    # Main Payaza Account (balance / account_reference)
    # ------------------------------------------------------------------

    def view_main_accounts(self) -> dict:
        """
        Retrieve all main Payaza accounts for the authenticated merchant.

        Each currency (NGN, GHS, etc.) appears as a separate item in ``data``.
        Use ``payazaAccountReference`` from the item whose ``currency`` matches
        the payout you want to send — that value is passed as
        ``account_reference`` to :meth:`payaza.resources.payouts.Payouts.initiate_payout`.

        Key response fields per account:
            - ``payazaAccountReference``: Reference for transfer requests.
            - ``accountBalance``: Available balance for that currency.
            - ``currency`` / ``country``: Account currency and country.
            - ``status``: Should be ``"ACTIVE"`` before initiating transfers.
            - ``postNoDebit``: If ``True``, outbound payouts are blocked.
            - ``virtualAccounts``: Virtual accounts assigned to this main account.

        Requires ``X-TenantID`` (test | live).

        Returns:
            dict: API response with a ``data`` list of main accounts and
            optional pagination metadata.
        """
        return self._client.get(
            "/live/payaza-account/api/v1/mainaccounts/merchant/enquiry/main",
            headers=self._client.tenant_headers(),
        )

    # ------------------------------------------------------------------
    # Account Name Enquiry (beneficiary lookup)
    # ------------------------------------------------------------------

    def fetch_account_details(
        self,
        *,
        currency: str,
        bank_code: str,
        account_number: str,
    ) -> dict:
        """
        Fetch account details (e.g., account name) from a provider using the account number and bank code.

        This is typically used to verify the account name before initiating a payout.

        Requires ``X-TenantID`` (test | live).

        **Live mode:** your server IP must be whitelisted on the Payaza dashboard
        (Settings → Developers → IP Whitelisting) for all Transfer APIs.

        Args:
            currency: The currency code (e.g., "NGN").
            bank_code: The bank code of the account provider.
            account_number: The account number to query.

        Returns:
            dict: API response containing the account details, such as the account name.
        """
        service_payload = {
            "currency": currency,
            "bank_code": bank_code,
            "account_number": account_number,
        }
        payload = {
            "service_payload": service_payload
        }

        return self._client.post(
            "/live/payaza-account/api/v1/mainaccounts/merchant/provider/enquiry",
            payload,
            headers=self._client.tenant_headers(),
        )
