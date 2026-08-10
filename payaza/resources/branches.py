"""
Payaza Branches API resource.

Fetch merchant branches created under a Payaza account.
"""
from __future__ import annotations

from payaza.resources.base import Resource


class Branches(Resource):
    """Interact with the Payaza Branches API."""

    def list(self) -> dict:
        """
        Fetch all branches created for the authenticated merchant.

        Returns branch name, status, ``branch_id``, associated account name,
        and creation timestamp, plus pagination metadata.

        ``X-TenantID`` is not required for this endpoint (Authorization only).

        Returns:
            dict: API response with ``data`` (list of branches) and ``meta``.
        """
        return self._client.get("/live/branches/api/v1/merchant-branches")
