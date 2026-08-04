"""
Payaza Sub Accounts API resource.

Sub-accounts segment internal business units under your main Payaza account.
They are for organizational use only — not external merchant onboarding.

Requires ``X-TenantID`` (test | live).
"""
from __future__ import annotations

from payaza.resources.base import Resource


class SubAccounts(Resource):
    """Interact with the Payaza Sub Accounts API."""

    def create(
        self,
        *,
        main_account_payaza_reference: str,
        name: str,
        currency: str,
        country: str,
    ) -> dict:
        """
        Create a sub-account under your main Payaza account.

        The response includes a ``payazaAccountReference`` for the sub-account
        and any attached virtual accounts. Use that reference for enquiry and
        when routing balances/payouts from the sub-account.

        Requires ``X-TenantID`` (test | live).

        Args:
            main_account_payaza_reference: Main account reference from
                :meth:`payaza.resources.accounts.Accounts.view_main_accounts`
                (``payazaAccountReference`` for the desired currency).
            name: Display name for the sub-account (internal unit name).
            currency: Currency code (e.g. ``NGN``).
            country: ISO 3166-1 alpha-3 country code (e.g. ``NGA``).

        Returns:
            dict: Creation response with sub-account details in ``data``.
        """
        payload = {
            "mainAccountPayazaReference": main_account_payaza_reference,
            "name": name,
            "currency": currency,
            "country": country,
        }
        return self._client.post(
            "/live/payaza-account/api/v1/subaccounts/merchant",
            payload,
            headers=self._client.tenant_headers(),
        )

    def view(self, payaza_sub_account_reference: str) -> dict:
        """
        Retrieve sub-account details by Payaza sub-account reference.

        Args:
            payaza_sub_account_reference: Sub-account ``payazaAccountReference``
                returned when the sub-account was created.

        Returns:
            dict: Sub-account details (balance, status, virtual accounts, etc.).
        """
        path = (
            "/live/payaza-account/api/v1/subaccounts/merchant/enquiry/"
            f"{payaza_sub_account_reference}"
        )
        return self._client.get(path, headers=self._client.tenant_headers())
