"""
Payaza Transaction Reporting API resource.

Configure automated transaction reports emailed to your team.

Both endpoints require an ``is_encrypted`` header that controls whether
the response body is encrypted. This SDK sends ``false`` by default.

Known issue (December 2026): Payaza's sandbox answers these endpoints with
``401 Session expired`` for API-key requests, even though the API reference
says API-key auth is supported. The SDK sends exactly what the reference
describes; confirm with Payaza support whether your account needs the
feature enabled.
"""
from __future__ import annotations

from typing import Any, List, Optional

from payaza.resources.base import Resource

_PATH = "/live/merchant-settings/report-preferences"

_FREQUENCIES = ("DAILY", "WEEKLY", "MONTHLY")
_FORMATS = ("CSV", "XLSX")


class ReportPreferences(Resource):
    """Interact with the Payaza Transaction Reporting API."""

    @staticmethod
    def _headers(is_encrypted: bool) -> dict:
        return {"is_encrypted": "true" if is_encrypted else "false"}

    def get(self, *, is_encrypted: bool = False) -> dict:
        """
        Get your current transaction reporting preferences.

        Args:
            is_encrypted: Ask Payaza to encrypt the response. Defaults to False.

        Returns:
            dict: Your reporting preferences.
        """
        return self._client.get(_PATH, headers=self._headers(is_encrypted))

    def set(
        self,
        *,
        include_collections: Optional[bool] = None,
        include_payouts: Optional[bool] = None,
        frequency: Optional[str] = None,
        file_format: Optional[str] = None,
        recipients: Optional[List[str]] = None,
        enabled: Optional[bool] = None,
        is_encrypted: bool = False,
    ) -> dict:
        """
        Create or update your transaction reporting preferences.

        Only the fields you pass are sent.

        Args:
            include_collections: Include collection transactions.
            include_payouts: Include payout transactions.
            frequency: ``"DAILY"``, ``"WEEKLY"`` or ``"MONTHLY"``.
            file_format: ``"CSV"`` or ``"XLSX"``.
            recipients: Email addresses that receive the reports.
            enabled: Turn automated reporting on or off.
            is_encrypted: Ask Payaza to encrypt the response. Defaults to False.

        Returns:
            dict: The saved preferences.
        """
        if frequency is not None and frequency not in _FREQUENCIES:
            raise ValueError(f"frequency must be one of {_FREQUENCIES}")
        if file_format is not None and file_format not in _FORMATS:
            raise ValueError(f"file_format must be one of {_FORMATS}")

        payload: dict[str, Any] = {
            k: v
            for k, v in {
                "include_collections": include_collections,
                "include_payouts": include_payouts,
                "frequency": frequency,
                "file_format": file_format,
                "recipients": recipients,
                "enabled": enabled,
            }.items()
            if v is not None
        }
        return self._client.post(_PATH, payload, headers=self._headers(is_encrypted))
