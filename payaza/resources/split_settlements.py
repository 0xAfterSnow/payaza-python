"""
Payaza Split Settlements API resource.

Create and manage split settlement accounts so a portion of each payment
goes to a beneficiary bank account (percentage or flat).

Requires ``X-TenantID`` (test | live).
"""
from __future__ import annotations

from typing import Optional

from payaza.resources.base import Resource

_BASE = "/live/settlement/settlement/merchant/split-account"


class SplitSettlements(Resource):
    """Interact with the Payaza Split Settlements API."""

    def create(
        self,
        *,
        account_no: str,
        account_name: str,
        bank_code: str,
        name: str,
        email: str,
        currency: str,
        country: str,
        split_type: str,
        split_value: float,
    ) -> dict:
        """
        Create a split settlement account for a beneficiary.

        ``split_type`` is ``PERCENTAGE`` or ``FLAT``. ``split_value`` is the
        amount **you (the merchant) retain** — the remainder goes to the
        beneficiary. The response ``data.code`` can be used with Checkout.

        Requires ``X-TenantID`` (test | live).

        Args:
            account_no: Beneficiary bank account number.
            account_name: Beneficiary bank account name.
            bank_code: Beneficiary bank code.
            name: Label for this split account profile.
            email: Beneficiary email.
            currency: ISO 4217 currency (e.g. ``NGN``).
            country: ISO 3166-1 alpha-3 country (e.g. ``NGA``).
            split_type: ``PERCENTAGE`` or ``FLAT``.
            split_value: Percentage (0–100) or flat amount you retain.

        Returns:
            dict: Creation result including ``data.id`` and ``data.code``.
        """
        payload = {
            "account_no": account_no,
            "account_name": account_name,
            "bank_code": bank_code,
            "name": name,
            "email": email,
            "currency": currency,
            "country": country,
            "split_type": split_type,
            "split_value": split_value,
        }
        return self._client.post(
            _BASE,
            payload,
            headers=self._client.tenant_headers(),
        )

    def list(self, *, page: int, size: int) -> dict:
        """
        Fetch paginated split accounts for the authenticated merchant.

        Args:
            page: Page number (required by the API).
            size: Page size (required).

        Returns:
            dict: ``data.items`` plus pagination fields.
        """
        return self._client.get(
            _BASE,
            params={"page": page, "size": size},
            headers=self._client.tenant_headers(),
        )

    def update(
        self,
        split_account_id: int,
        *,
        active: bool,
        account_no: Optional[str] = None,
        account_name: Optional[str] = None,
        bank_code: Optional[str] = None,
        name: Optional[str] = None,
        email: Optional[str] = None,
        currency: Optional[str] = None,
        country: Optional[str] = None,
        split_type: Optional[str] = None,
        split_value: Optional[float] = None,
    ) -> dict:
        """
        Update an existing split account.

        ``active`` is required. Other fields are optional and only sent when set.

        Args:
            split_account_id: Numeric id from create/list response.
            active: Whether the split account remains active.
            account_no: Optional new beneficiary account number.
            account_name: Optional new account name.
            bank_code: Optional new bank code.
            name: Optional new profile name.
            email: Optional new email.
            currency: Optional currency.
            country: Optional country.
            split_type: Optional ``PERCENTAGE`` or ``FLAT``.
            split_value: Optional split value.

        Returns:
            dict: Updated split account payload.
        """
        payload: dict = {"active": active}
        if account_no is not None:
            payload["account_no"] = account_no
        if account_name is not None:
            payload["account_name"] = account_name
        if bank_code is not None:
            payload["bank_code"] = bank_code
        if name is not None:
            payload["name"] = name
        if email is not None:
            payload["email"] = email
        if currency is not None:
            payload["currency"] = currency
        if country is not None:
            payload["country"] = country
        if split_type is not None:
            payload["split_type"] = split_type
        if split_value is not None:
            payload["split_value"] = split_value

        return self._client.put(
            f"{_BASE}/{split_account_id}",
            payload,
            headers=self._client.tenant_headers(),
        )

    def delete(self, split_account_id: int) -> dict:
        """
        Delete a split account by id.

        Args:
            split_account_id: Numeric id from create/list response.

        Returns:
            dict: Deletion confirmation.
        """
        return self._client.delete(
            f"{_BASE}/{split_account_id}",
            headers=self._client.tenant_headers(),
        )
