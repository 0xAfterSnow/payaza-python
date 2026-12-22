"""Deprecated methods still work but warn."""

import pytest
import responses as rsps


@rsps.activate
def test_eur_accounts_warns(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/euro/acceptable-ids",
        json={"success": True, "data": []},
        status=200,
    )
    with pytest.warns(DeprecationWarning, match="client.customers"):
        resp = client.eur_accounts.list_acceptable_ids()
    assert resp["success"] is True


@rsps.activate
def test_delete_token_warns(client, base_url):
    rsps.add(
        rsps.DELETE,
        f"{base_url}/live/card/merchant/tokenization/token/tok_1",
        json={"success": True},
        status=200,
    )
    with pytest.warns(DeprecationWarning, match="tokenization"):
        client.collections.delete_token("tok_1")


def test_non_deprecated_method_does_not_warn(client):
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        # Accessing resources must not warn.
        assert client.payment_links is not None
        assert client.customers is not None
