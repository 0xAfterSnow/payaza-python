"""Tests for miscellaneous utility endpoints (bank codes, etc.)."""

import responses as rsps
import pytest
from payaza import PayazaAPIError


# --------------------------------------------------
# Bank Codes
# --------------------------------------------------

@rsps.activate
def test_get_bank_codes_success(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/banks/NGN",
        json={
            "status": "success",
            "data": [
                {"bankName": "Access Bank", "bankCode": "000014"},
                {"bankName": "GTBank", "bankCode": "000013"},
            ],
        },
        status=200,
    )

    resp = client.misc.get_bank_codes("NGN")

    sent = rsps.calls[0].request
    assert sent.headers["X-TenantID"] == "test"
    assert "X-ProductID" not in sent.headers or sent.headers.get("X-ProductID") in (None, "")
    assert resp["status"] == "success"
    assert len(resp["data"]) == 2


@rsps.activate
def test_get_bank_codes_error_raises(client, base_url):
    rsps.add(
        rsps.GET,
        f"{base_url}/live/payaza-account/api/v1/mainaccounts/merchant/banks/XXX",
        json={"message": "Invalid currency"},
        status=400,
    )

    with pytest.raises(PayazaAPIError):
        client.misc.get_bank_codes("XXX")
