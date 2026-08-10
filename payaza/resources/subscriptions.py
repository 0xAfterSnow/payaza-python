"""
Payaza Subscriptions API resource.

Plans, subscriptions, lifecycle, ad-hoc charges, history, and invoices.
Uses Authorization only (``X-TenantID`` / ``X-ProductID`` not required).
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from payaza.resources.base import Resource

_BASE = "/live/subscription/api/v1"


class Subscriptions(Resource):
    """Interact with Payaza subscription plans, billing, and invoices."""

    # ------------------------------------------------------------------
    # Plans
    # ------------------------------------------------------------------

    def create_plan(
        self,
        *,
        name: str,
        amount: float,
        currency: str,
        interval: str,
        trial_period_days: int,
        description: Optional[str] = None,
        billing_limit: Optional[int] = None,
    ) -> dict:
        """
        Create a subscription plan.

        Args:
            name: Plan name.
            amount: Plan price.
            currency: ISO 4217 currency (e.g. ``NGN``).
            interval: Billing interval (e.g. ``MONTHLY``).
            trial_period_days: Free trial length in days (use ``0`` for none).
            description: Optional plan description.
            billing_limit: Optional max number of billing cycles.

        Returns:
            dict: Created plan including ``planCode``.
        """
        payload: Dict[str, Any] = {
            "name": name,
            "amount": amount,
            "currency": currency,
            "interval": interval,
            "trialPeriodDays": trial_period_days,
        }
        if description is not None:
            payload["description"] = description
        if billing_limit is not None:
            payload["billingLimit"] = billing_limit

        return self._client.post(f"{_BASE}/subscription-plans", payload)

    def list_plans(
        self,
        *,
        page: int,
        size: int,
        status: Optional[str] = None,
    ) -> dict:
        """
        List subscription plans (paginated).

        Args:
            page: Page number.
            size: Page size.
            status: Optional filter — ``ACTIVE`` or ``ARCHIVED``.

        Returns:
            dict: Paginated plans in ``data.content``.
        """
        params: Dict[str, Any] = {"page": page, "size": size}
        if status is not None:
            params["status"] = status
        return self._client.get(f"{_BASE}/subscription-plans", params=params)

    def get_plan(self, plan_code: str) -> dict:
        """
        Get a plan by ``planCode``.

        Args:
            plan_code: Plan code from create/list (e.g. ``PLN_821DCFD``).

        Returns:
            dict: Plan details.
        """
        return self._client.get(f"{_BASE}/subscription-plans/{plan_code}")

    def update_plan(
        self,
        plan_code: str,
        *,
        name: Optional[str] = None,
        description: Optional[str] = None,
        trial_period_days: Optional[int] = None,
        billing_limit: Optional[int] = None,
    ) -> dict:
        """
        Update editable plan fields (name, description, trial, billing limit).

        Args:
            plan_code: Plan code to update.
            name: Optional new name.
            description: Optional new description.
            trial_period_days: Optional new trial days.
            billing_limit: Optional new billing limit.

        Returns:
            dict: Updated plan.
        """
        payload: Dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if trial_period_days is not None:
            payload["trialPeriodDays"] = trial_period_days
        if billing_limit is not None:
            payload["billingLimit"] = billing_limit

        return self._client.patch(
            f"{_BASE}/subscription-plans/{plan_code}",
            payload,
        )

    # ------------------------------------------------------------------
    # Create / read subscriptions
    # ------------------------------------------------------------------

    def create(
        self,
        *,
        customer_email: str,
        plan_code: str,
        card_details: dict,
    ) -> dict:
        """
        Create a subscription: enroll the customer's card and start the plan.

        Args:
            customer_email: Customer email (subscription identity).
            plan_code: Plan code from :meth:`create_plan` / :meth:`list_plans`.
            card_details: Card enrollment payload, e.g.::

                {
                    "cardNumber": "...",
                    "expiryMonth": "01",
                    "expiryYear": "30",
                    "securityCode": "123",
                    "cardHolderName": "John Doe",
                    "present": True,
                }

        Returns:
            dict: Created subscription details.
        """
        payload = {
            "customerEmail": customer_email,
            "planCode": plan_code,
            "cardDetails": card_details,
        }
        return self._client.post(f"{_BASE}/subscriptions", payload)

    def get(self, subscription_id: int) -> dict:
        """
        Get a subscription by id.

        Args:
            subscription_id: Subscription id.

        Returns:
            dict: Subscription details.
        """
        return self._client.get(f"{_BASE}/subscriptions/{subscription_id}")

    def list(
        self,
        *,
        page: int,
        size: int,
        status: str,
    ) -> dict:
        """
        List subscriptions (paginated).

        Args:
            page: Page number.
            size: Page size.
            status: Status filter (e.g. ``ACTIVE``, ``PAUSED``, ``CANCELLED``).

        Returns:
            dict: Paginated subscriptions in ``data.content``.
        """
        return self._client.get(
            f"{_BASE}/subscriptions",
            params={"page": page, "size": size, "status": status},
        )

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def cancel(self, subscription_id: int, *, reason: str) -> dict:
        """
        Permanently cancel a subscription.

        Args:
            subscription_id: Subscription id.
            reason: Cancellation reason (e.g. ``customer_request``).

        Returns:
            dict: Cancelled subscription payload.
        """
        return self._client.patch(
            f"{_BASE}/subscriptions/{subscription_id}/cancel",
            {"reason": reason},
        )

    def pause(
        self,
        subscription_id: int,
        *,
        resume_at: Optional[str] = None,
    ) -> dict:
        """
        Pause recurring billing for a subscription.

        Args:
            subscription_id: Subscription id.
            resume_at: Optional ISO datetime when billing should auto-resume.

        Returns:
            dict: Paused subscription payload.
        """
        payload: Dict[str, Any] = {}
        if resume_at is not None:
            payload["resumeAt"] = resume_at
        return self._client.patch(
            f"{_BASE}/subscriptions/{subscription_id}/pause",
            payload,
        )

    def resume(self, subscription_id: int) -> dict:
        """
        Resume a paused subscription.

        Args:
            subscription_id: Subscription id.

        Returns:
            dict: Resumed subscription payload.
        """
        return self._client.patch(
            f"{_BASE}/subscriptions/{subscription_id}/resume",
            {},
        )

    def change_plan(
        self,
        subscription_id: int,
        *,
        new_plan_code: str,
        effective: Optional[str] = None,
        prorate: Optional[bool] = None,
    ) -> dict:
        """
        Change the subscription to another plan.

        Args:
            subscription_id: Subscription id.
            new_plan_code: Target plan code.
            effective: ``IMMEDIATELY`` or ``NEXT_CYCLE``.
            prorate: Whether to prorate the current cycle.

        Returns:
            dict: Updated subscription payload.
        """
        payload: Dict[str, Any] = {"newPlanCode": new_plan_code}
        if effective is not None:
            payload["effective"] = effective
        if prorate is not None:
            payload["prorate"] = prorate
        return self._client.post(
            f"{_BASE}/subscriptions/{subscription_id}/change-plan",
            payload,
        )

    # ------------------------------------------------------------------
    # Charges
    # ------------------------------------------------------------------

    def charge_now(
        self,
        subscription_id: int,
        *,
        idempotency_key: str,
    ) -> dict:
        """
        Trigger the next scheduled recurring charge immediately.

        Args:
            subscription_id: Subscription id.
            idempotency_key: Unique key to prevent duplicate charges.

        Returns:
            dict: Charge result (may include 3DS fields if action required).
        """
        return self._client.post(
            f"{_BASE}/subscriptions/{subscription_id}/charge-now",
            {"idempotencyKey": idempotency_key},
        )

    def charge_custom(
        self,
        subscription_id: int,
        *,
        amount: float,
        currency: str,
        description: str,
        idempotency_key: Optional[str] = None,
        counts_as_cycle: Optional[bool] = None,
    ) -> dict:
        """
        Process an off-cycle / custom charge on an active subscription.

        Args:
            subscription_id: Subscription id.
            amount: Amount to charge.
            currency: ISO 4217 currency.
            description: Reason for the charge.
            idempotency_key: Optional unique key to prevent duplicates.
            counts_as_cycle: Whether this counts as a normal billing cycle.

        Returns:
            dict: Charge result.
        """
        payload: Dict[str, Any] = {
            "amount": amount,
            "currency": currency,
            "description": description,
        }
        if idempotency_key is not None:
            payload["idempotencyKey"] = idempotency_key
        if counts_as_cycle is not None:
            payload["countsAsCycle"] = counts_as_cycle
        return self._client.post(
            f"{_BASE}/subscriptions/{subscription_id}/charge-custom",
            payload,
        )

    # ------------------------------------------------------------------
    # History / upcoming
    # ------------------------------------------------------------------

    def list_charges(
        self,
        subscription_id: int,
        *,
        page: int,
        size: int,
    ) -> dict:
        """
        List charge history for a subscription.

        Args:
            subscription_id: Subscription id.
            page: Page number.
            size: Page size.

        Returns:
            dict: Paginated charge history.
        """
        return self._client.get(
            f"{_BASE}/subscriptions/{subscription_id}/charges",
            params={"page": page, "size": size},
        )

    def list_events(
        self,
        subscription_id: int,
        *,
        page: int,
        size: int,
    ) -> dict:
        """
        List lifecycle events for a subscription (audit trail).

        Args:
            subscription_id: Subscription id.
            page: Page number.
            size: Page size.

        Returns:
            dict: Paginated event history.
        """
        return self._client.get(
            f"{_BASE}/subscriptions/{subscription_id}/events",
            params={"page": page, "size": size},
        )

    def upcoming_charges(
        self,
        subscription_id: int,
        *,
        count: int = 5,
    ) -> dict:
        """
        List upcoming scheduled charges for a subscription.

        Args:
            subscription_id: Subscription id.
            count: Number of upcoming charges to return (default 5).

        Returns:
            dict: Upcoming charge dates and amounts.
        """
        return self._client.get(
            f"{_BASE}/subscriptions/{subscription_id}/upcoming",
            params={"count": count},
        )

    # ------------------------------------------------------------------
    # Invoices
    # ------------------------------------------------------------------

    def list_invoices(
        self,
        *,
        page: int,
        size: int,
        status: str,
        subscription_id: int,
        from_date: str,
        to_date: str,
    ) -> dict:
        """
        List invoices for the merchant (filtered).

        Args:
            page: Page number.
            size: Page size.
            status: Invoice status filter.
            subscription_id: Subscription id to filter by.
            from_date: Range start (date string as accepted by the API).
            to_date: Range end.

        Returns:
            dict: Paginated invoices.
        """
        return self._client.get(
            f"{_BASE}/invoices",
            params={
                "page": page,
                "size": size,
                "status": status,
                "subscriptionId": subscription_id,
                "from": from_date,
                "to": to_date,
            },
        )

    def get_invoice(self, invoice_id: str) -> dict:
        """
        Get a single invoice by id.

        Args:
            invoice_id: Invoice identifier.

        Returns:
            dict: Invoice details.
        """
        # OpenAPI path is /api/v1/invoices/{invoiceId} (no /subscription prefix)
        return self._client.get(f"/live/api/v1/invoices/{invoice_id}")
