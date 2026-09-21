"""Tests for webhook HMAC verification and signed transfer requests."""

import base64
import hashlib
import hmac
import json

import responses as rsps

from payaza import Payaza, sign_payload, verify_signature


def _expected(payload: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha512).digest()
    return base64.b64encode(digest).decode("ascii")


def test_verify_signature_matches_hmac_sha512_base64():
    body = b'{"transaction_reference":"PTSA1220246261518348000"}'
    secret = "PZ78-SKLIVE-TEST"
    signature = _expected(body, secret)

    assert sign_payload(body, secret) == signature
    assert verify_signature(body, signature, secret) is True
    assert verify_signature(body.decode(), signature, secret) is True


def test_verify_signature_rejects_mismatch_and_blank():
    body = b'{"transaction_reference":"abc"}'
    secret = "secret"
    assert verify_signature(body, _expected(body, "other"), secret) is False
    assert verify_signature(body, "", secret) is False
    assert verify_signature(b'{"transaction_reference":"changed"}', _expected(body, secret), secret) is False


@rsps.activate
def test_initiate_payout_signs_exact_body(base_url):
    secret = "PZ78-SKLIVE-TEST"
    client = Payaza(api_key="test_key_abc123", sandbox=True, payout_secret_key=secret)
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payout-receptor/payout",
        json={"status": "success"},
        status=200,
    )

    client.payouts.initiate_payout(
        transaction_type="nuban",
        payout_amount=50,
        transaction_pin=114299,
        account_reference="1010005557",
        currency="NGN",
        country="NGA",
        payout_beneficiaries=[
            {
                "credit_amount": 50,
                "account_number": "8031001234",
                "account_name": "John Doe",
                "narration": "Test",
                "transaction_reference": "Testsignature1",
                "bank_code": "000013",
            }
        ],
        sender={
            "sender_name": "Jane Doe",
            "sender_phone_number": "01234595",
            "sender_address": "123, Ace Street",
        },
    )

    sent = rsps.calls[0].request
    raw = sent.body if isinstance(sent.body, bytes) else sent.body.encode("utf-8")
    assert sent.headers["X-Payaza-Signature"] == _expected(raw, secret)
    assert json.loads(raw)["transaction_type"] == "nuban"
    assert b": " not in raw


@rsps.activate
def test_initiate_payout_without_secret_omits_signature(client, base_url):
    rsps.add(
        rsps.POST,
        f"{base_url}/live/payout-receptor/payout",
        json={"status": "success"},
        status=200,
    )
    client.payouts.initiate_payout(
        transaction_type="nuban",
        payout_amount=50,
        transaction_pin=114299,
        account_reference="1010005557",
        currency="NGN",
        payout_beneficiaries=[
            {
                "credit_amount": 50,
                "account_number": "8031001234",
                "account_name": "John Doe",
                "narration": "Test",
                "transaction_reference": "Testsignature2",
                "bank_code": "000013",
                "sender": {
                    "sender_name": "Jane Doe",
                    "sender_phone_number": "01234595",
                    "sender_address": "123, Ace Street",
                },
            }
        ],
    )
    assert "X-Payaza-Signature" not in rsps.calls[0].request.headers
