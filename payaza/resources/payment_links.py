"""
Payaza Payment Links API resource.

Create shareable checkout links with a fixed or open amount, then manage
and track them. Use your **public** API key.

``X-TenantID`` is not required.
"""
from __future__ import annotations

from typing import Any, Optional

from payaza.resources.base import Resource

_BASE = "/live/payment-link/merchant"

_FEE_BEARERS = ("Business", "Customer")


def _drop_none(values: dict) -> dict:
    return {k: v for k, v in values.items() if v is not None}


class PaymentLinks(Resource):
    """Interact with the Payaza Payment Links API."""

    def create(
        self,
        *,
        payment_link_name: str,
        has_fixed_amount: bool,
        country_code: str,
        currency_code: str,
        fee_bearer_type: str,
        payment_amount: Optional[float] = None,
        payment_description: Optional[str] = None,
        custom_url: Optional[str] = None,
        collect_customer_first_and_last_name: Optional[bool] = None,
        collect_customer_email: Optional[bool] = None,
        collect_customer_phone_number: Optional[bool] = None,
        redirect_url: Optional[str] = None,
        payment_link_image: Optional[str] = None,
    ) -> dict:
        """
        Create a payment link.

        Args:
            payment_link_name: Title of the payment link.
            has_fixed_amount: ``True`` to charge a set amount, ``False`` to let
                the customer choose.
            country_code: 3-letter ISO country code (e.g. ``"NGA"``).
            currency_code: 3-letter ISO currency code (e.g. ``"NGN"``).
            fee_bearer_type: Who pays processing fees: ``"Business"`` or ``"Customer"``.
            payment_amount: Amount to charge. Required when ``has_fixed_amount`` is True.
            payment_description: What the link is for.
            custom_url: Custom slug (e.g. ``"techmeetup2027"`` → ``/pay/techmeetup2027``).
            collect_customer_first_and_last_name: Ask for the customer's full name.
            collect_customer_email: Ask for the customer's email.
            collect_customer_phone_number: Ask for the customer's phone number.
            redirect_url: Where to send the customer after a successful payment.
            payment_link_image: URL of a logo or image shown on the link.

        Returns:
            dict: API response with the created payment link.

        Raises:
            ValueError: If ``fee_bearer_type`` is invalid, or ``has_fixed_amount``
                is True without ``payment_amount``.
        """
        if fee_bearer_type not in _FEE_BEARERS:
            raise ValueError(f"fee_bearer_type must be one of {_FEE_BEARERS}")
        if has_fixed_amount and payment_amount is None:
            raise ValueError("payment_amount is required when has_fixed_amount is True")

        payload = {
            "payment_link_name": payment_link_name,
            "has_fixed_amount": has_fixed_amount,
            "country_code": country_code,
            "currency_code": currency_code,
            "fee_bearer_type": fee_bearer_type,
        }
        payload.update(
            _drop_none(
                {
                    "payment_amount": payment_amount,
                    "payment_description": payment_description,
                    "custom_url": custom_url,
                    "collect_customer_first_and_last_name": collect_customer_first_and_last_name,
                    "collect_customer_email": collect_customer_email,
                    "collect_customer_phone_number": collect_customer_phone_number,
                    "redirect_url": redirect_url,
                    "payment_link_image": payment_link_image,
                }
            )
        )
        return self._client.post(f"{_BASE}/create-payment-link", payload)

    def update(
        self,
        link_id: int,
        *,
        payment_description: Optional[str] = None,
        has_fixed_amount: Optional[bool] = None,
        payment_amount: Optional[float] = None,
        country_code: Optional[str] = None,
        currency_code: Optional[str] = None,
        collect_customer_first_and_last_name: Optional[bool] = None,
        collect_customer_email: Optional[bool] = None,
        collect_customer_phone_number: Optional[bool] = None,
        success_message: Optional[str] = None,
        failure_message: Optional[str] = None,
        redirect_url: Optional[str] = None,
        custom_url: Optional[str] = None,
        additional_info: Optional[str] = None,
        fee_bearer_type: Optional[str] = None,
        payment_link_image: Optional[str] = None,
    ) -> dict:
        """
        Update a payment link. Only the fields you pass are sent.

        Args:
            link_id: The payment link's id.
            payment_description: What the link is for.
            has_fixed_amount: Whether the link charges a set amount.
            payment_amount: Amount to charge when the amount is fixed.
            country_code: 3-letter ISO country code.
            currency_code: 3-letter ISO currency code.
            collect_customer_first_and_last_name: Ask for the customer's full name.
            collect_customer_email: Ask for the customer's email.
            collect_customer_phone_number: Ask for the customer's phone number.
            success_message: Shown after a successful payment.
            failure_message: Shown if the payment fails.
            redirect_url: Where to send the customer after a successful payment.
            custom_url: Custom slug for the link.
            additional_info: Extra information or instructions.
            fee_bearer_type: ``"Business"`` or ``"Customer"``.
            payment_link_image: URL of a logo or image shown on the link.

        Returns:
            dict: API response with the updated payment link.
        """
        if fee_bearer_type is not None and fee_bearer_type not in _FEE_BEARERS:
            raise ValueError(f"fee_bearer_type must be one of {_FEE_BEARERS}")

        payload: dict[str, Any] = _drop_none(
            {
                "payment_description": payment_description,
                "has_fixed_amount": has_fixed_amount,
                "payment_amount": payment_amount,
                "country_code": country_code,
                "currency_code": currency_code,
                "collect_customer_first_and_last_name": collect_customer_first_and_last_name,
                "collect_customer_email": collect_customer_email,
                "collect_customer_phone_number": collect_customer_phone_number,
                "success_message": success_message,
                "failure_message": failure_message,
                "redirect_url": redirect_url,
                "custom_url": custom_url,
                "additional_info": additional_info,
                "fee_bearer_type": fee_bearer_type,
                "payment_link_image": payment_link_image,
            }
        )
        return self._client.patch(
            f"{_BASE}/update-payment-link?link_id={int(link_id)}", payload
        )

    def activate(self, link_id: int) -> dict:
        """
        Activate a deactivated payment link.

        Args:
            link_id: The payment link's id.

        Returns:
            dict: API response.
        """
        return self._client.patch(f"{_BASE}/activate-payment-link?link_id={int(link_id)}")

    def deactivate(self, link_id: int) -> dict:
        """
        Deactivate an active payment link.

        Args:
            link_id: The payment link's id.

        Returns:
            dict: API response.
        """
        return self._client.patch(f"{_BASE}/deactivate-payment-link?link_id={int(link_id)}")

    def list(self, *, page: int, size: int, search: Optional[str] = None) -> dict:
        """
        Fetch the payment links you have created.

        Args:
            page: Page number.
            size: Records per page.
            search: Optional search term to filter links.

        Returns:
            dict: Paginated list of payment links.
        """
        params: dict[str, Any] = {"page": page, "size": size}
        if search is not None:
            params["search"] = search
        return self._client.get(f"{_BASE}/fetch-payment-links", params=params)

    def list_transactions(self, link_id: int, *, page: int) -> dict:
        """
        Fetch the transactions made through a payment link.

        Args:
            link_id: The payment link's id.
            page: Page number.

        Returns:
            dict: Paginated list of transactions.
        """
        return self._client.get(
            f"{_BASE}/fetch-payment-link-transactions",
            params={"link_id": link_id, "page": page},
        )
