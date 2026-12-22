"""
Payaza Payouts API resource.

Payouts (disbursements) let you send money to bank accounts,
mobile wallets, and other destinations.
"""
from __future__ import annotations

import json
from typing import Optional

from payaza.resources.base import Resource
from payaza.webhooks import sign_payload


class Payouts(Resource):
    """Interact with the Payaza Payouts / Disbursements API."""

    # ------------------------------------------------------------------
    # Payouts
    # ------------------------------------------------------------------

    # Bank Transfers & Mobile Money
    def initiate_payout(
        self,
        *,
        transaction_type: str,
        payout_amount: float,
        transaction_pin: int,
        account_reference: str,
        currency: str,
        payout_beneficiaries: list[dict],
        sender: Optional[dict] = None,
        country: Optional[str] = None,
        secret_key: Optional[str] = None,
    ) -> dict:
        """
        Initiate a transfer from your Payaza account to a bank account or mobile money account.

        The request structure varies by currency – see the official documentation for details.

        **Live mode:** your server IP must be whitelisted on the Payaza dashboard
        (Settings → Developers → IP Whitelisting) before any Transfer API works.
        For XOF payouts, the ``country`` parameter is required.

        Per Payaza docs, each beneficiary must include a ``sender`` object. You can either:

        - Pass ``sender`` here and it will be applied to every beneficiary that does not
          already define its own ``sender``, or
        - Include ``sender`` on each item in ``payout_beneficiaries``.

        Args:
            transaction_type: The type of account being transferred to.
                For NGN: "nuban"
                For GHS: "mobile_money" or "ghipps"
                For UGX: "mobile_money"
                For TZS: "mobile_money" or "tiss"
                For KES: "mobile_money" or "kepss"
                For XOF: "mobile_money" or "wave"
                For XAF: "mobile_money"
                For LRD / SLE: "mobile_money"
                For ZAR: "RTC"
            payout_amount: The amount of the transaction.
            transaction_pin: Your unique transaction PIN.
            account_reference: The reference of your Payaza account for the given currency
                (obtained from the "View Payaza Account Details" API).
            currency: Transfer currency code (e.g., NGN, GHS, TZS, UGX, KES, XOF, XAF, ZAR).
            payout_beneficiaries: A list of beneficiary dictionaries, each containing:
                - credit_amount (float): Amount for this beneficiary.
                - account_number (str): Beneficiary account number (format depends on country).
                - account_name (str): Beneficiary account name.
                - bank_code (str): Beneficiary bank code.
                - narration (str): Narration (max 25 chars, no special characters).
                - transaction_reference (str): Unique reference for this beneficiary transaction.
                - sender (dict, optional if top-level ``sender`` is provided): Sender details.
            sender: Optional sender details applied to each beneficiary that does not already
                include ``sender``:
                - sender_name (str): Name of the sender.
                - sender_id (str, optional): Unique identifier of the sender.
                - sender_phone_number (str): Phone number of the sender.
                - sender_address (str): Address of the sender.
                - dial_code (str, optional): Country dial code (required for XAF payouts).
            country: ISO 3166-1 alpha-3 country code (required for XOF payouts).
            secret_key: Secret used to set ``X-Payaza-Signature`` on this request.
                Falls back to ``Payaza(payout_secret_key=...)``. Payaza must
                activate the account before signed transfers are accepted.
                The hashed bytes are the exact JSON body that is sent.

        Returns:
            dict: API response containing the payout result.
        """
        beneficiaries: list[dict] = []
        for beneficiary in payout_beneficiaries:
            entry = dict(beneficiary)
            if "sender" not in entry and sender is not None:
                entry["sender"] = sender
            beneficiaries.append(entry)

        service_payload: dict = {
            "payout_amount": payout_amount,
            "transaction_pin": transaction_pin,
            "account_reference": account_reference,
            "currency": currency,
            "payout_beneficiaries": beneficiaries,
        }
        if country is not None:
            service_payload["country"] = country

        payload = {
            "transaction_type": transaction_type,
            "service_payload": service_payload,
        }

        # Transfers require X-TenantID (test | live); X-ProductID is not required.
        # Compact JSON so a signature, when present, matches the body on the wire.
        body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        headers = self._client.tenant_headers()
        key = secret_key if secret_key is not None else self._client.payout_secret_key
        if key:
            headers["X-Payaza-Signature"] = sign_payload(body, key)
        return self._client.post(
            "/live/payout-receptor/payout",
            headers=headers,
            content=body,
        )
