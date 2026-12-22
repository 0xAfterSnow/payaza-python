"""
Payaza Miscellaneous API resource.
"""
from __future__ import annotations

from payaza.resources.base import Resource


class Misc(Resource):
    """Interact with Payaza utility endpoints (bank codes, etc.)."""

    # ------------------------------------------------------------------
    # Bank Codes (Transfers)
    # ------------------------------------------------------------------

    def get_bank_codes(self, currency_code: str) -> dict:
        """
        Fetch the list of available bank codes for a specific country/currency.

        Bank codes are used when initiating a transfer. Requires ``X-TenantID``
        (test | live).

        **Live mode:** your server IP must be whitelisted on the Payaza dashboard
        (Settings → Developers → IP Whitelisting) for all Transfer APIs.

        Args:
            currency_code: The currency code (e.g., "NGN", "GHS", "KES", "UGX",
                "TZS", "XOF", "XAF", "ZAR").

        Returns:
            dict: API response containing a list of banks with their codes and details.
        """
        path = f"/live/payaza-account/api/v1/mainaccounts/merchant/banks/{currency_code}"
        return self._client.get(path, headers=self._client.tenant_headers())
