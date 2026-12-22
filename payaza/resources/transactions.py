"""
Payaza Transactions API resource.
"""
from __future__ import annotations

from payaza.resources.base import Resource


class Transactions(Resource):
    """Interact with the Payaza Transactions API."""

    # ------------------------------------------------------------------
    # Transaction Status (Transfers)
    # ------------------------------------------------------------------

    def get_transaction_status(self, transaction_reference: str) -> dict:
        """
        Retrieve the status of a transfer using its unique transaction reference.

        Possible statuses returned:
            - TRANSACTION_INITIATED: Received and queued for processing.
            - NIP_SUCCESS: Transaction successful.
            - NIP_PENDING: Transaction still in progress.
            - NIP_FAILURE: Transaction failed.
            - ESCROW_SUCCESS: Amount deducted but processing by bank; may be reversed.

        Requires ``X-TenantID`` (test | live).

        **Live mode:** your server IP must be whitelisted on the Payaza dashboard
        (Settings → Developers → IP Whitelisting) for all Transfer APIs.

        Args:
            transaction_reference: The unique identifier of the transaction.

        Returns:
            dict: API response containing the transaction status and details.
        """
        path = (
            f"/live/payaza-account/api/v1/mainaccounts/merchant/"
            f"transaction/{transaction_reference}"
        )
        return self._client.get(path, headers=self._client.tenant_headers())
