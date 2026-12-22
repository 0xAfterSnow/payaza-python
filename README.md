# Payaza Python SDK

> Unofficial Python SDK for the [Payaza Africa](https://payaza.africa) API.

[![PyPI](https://img.shields.io/pypi/v/payaza)](https://pypi.org/project/payaza/)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Covers every operation in the [Payaza API reference](https://docs.payaza.africa) (checked December 2026): card and mobile money collections, virtual accounts, vIBANs, payment links, transfers, refunds and chargebacks, auth-capture-void, sub-accounts, split settlements, subscriptions, transaction reporting, plus webhook verification and signed transfers.

---

## Installation

```bash
pip install payaza
```

Requires Python 3.8+. The only dependency is `requests`.

---

## Quick start

```python
from payaza import Payaza

# Sandbox: use your Test Mode API key
client = Payaza(api_key="your-test-key", sandbox=True)

# Live: use your Live Mode API key
client = Payaza(api_key="your-live-key")

accounts = client.accounts.view_main_accounts()
```

Pass your API key as shown on the Payaza dashboard. The SDK Base64-encodes it for the `Authorization` header.

Payaza uses one base URL (`https://api.payaza.africa`) with a fixed `/live/` path for both environments. Sandbox vs live is decided by your API key and, on the APIs that need it, the `X-TenantID` header. `sandbox=True` sets that header to `test`.

---

## Usage

### Transfers

```python
# 1. Get the account reference for the currency you're sending from
accounts = client.accounts.view_main_accounts()
ngn = next(a for a in accounts["data"] if a["currency"] == "NGN")
account_reference = ngn["payazaAccountReference"]

# 2. Look up the bank code and verify the account name
banks = client.misc.get_bank_codes("NGN")
details = client.accounts.fetch_account_details(
    currency="NGN",
    bank_code="000013",
    account_number="0123456789",
)

# 3. Send the transfer. `sender` is copied into each beneficiary.
response = client.payouts.initiate_payout(
    transaction_type="nuban",
    payout_amount=1000,
    transaction_pin=1234,
    account_reference=account_reference,
    currency="NGN",
    payout_beneficiaries=[{
        "credit_amount": 1000,
        "account_number": "0123456789",
        "account_name": "John Doe",
        "bank_code": "000013",
        "narration": "Test payout",
        "transaction_reference": "TXN-001",
    }],
    sender={
        "sender_name": "Jane Doe",
        "sender_phone_number": "08012345678",
        "sender_address": "Lagos, Nigeria",
    },
)

# 4. Check its status
status = client.transactions.get_transaction_status("TXN-001")
```

> **Live mode:** Payaza only accepts Transfer and vIBAN requests from server IPs whitelisted on the dashboard under **Settings → Developers → IP Whitelisting**.

#### Signed transfers

If Payaza has enabled signed payouts on your account, give the client your payout secret. The SDK then signs the exact JSON body it sends and adds the `X-Payaza-Signature` header:

```python
client = Payaza(api_key="your-live-key", payout_secret_key="your-payout-secret")
```

You can also pass `secret_key=` on a single `initiate_payout(...)` call.

### Virtual accounts

```python
# NGN dynamic account (expires after 30 minutes by default)
va = client.virtual_accounts.create_dynamic_virtual_account(
    account_name="John Doe",
    bank_code="140",  # Globus. 117 = Fidelity, 1067 = 78 Finance, 1241 = FBNBank Ghana (GHS)
    account_reference="order-123",
    customer_first_name="John",
    customer_last_name="Doe",
    customer_email="john@example.com",
    transaction_amount=5000,
)

# Static account. NGN banks need a BVN; GHS (bank_code="1241") doesn't.
client.virtual_accounts.create_static_virtual_account(
    account_name="John Doe",
    bank_code="140",
    bvn="12345678901",
    bvn_validated=True,
    account_reference="customer-123",
    customer_first_name="John",
    customer_last_name="Doe",
    customer_email="john@example.com",
)

# KES static account. It is created in the background and Payaza sends
# no webhook, so poll until account_status is "Active".
client.virtual_accounts.create_kes_static_virtual_account(
    account_name="Test KES VA",
    account_reference="kes-ref-1",
)
status = client.virtual_accounts.get_kes_virtual_account_status("kes-ref-1")
```

### Payment links

```python
link = client.payment_links.create(
    payment_link_name="TechMeetup2027",
    has_fixed_amount=True,
    payment_amount=500,
    country_code="NGA",
    currency_code="NGN",
    fee_bearer_type="Customer",  # or "Business"
)
link_id = link["data"]["id"]

client.payment_links.deactivate(link_id)
client.payment_links.list_transactions(link_id, page=1)
```

### vIBANs (USD, GBP, EUR accounts for your customers)

```python
customer = client.customers.create_or_update(
    customer_reference="customer_account_001",  # 16 to 64 characters
    type="individual",
    email="john@example.com",
    phone="+2348012345679",
    country_code="NG",
    address={
        "street": "123 Main Street",
        "city": "Lagos",
        "subdivision": "Lagos",
        "postal_code": "100001",
        "country_code": "NG",
    },
    individual={"first_name": "John", "last_name": "Doe", "date_of_birth": "1990-01-15"},
    identifications=[{"type": "PASSPORT", "number": "A12345678", "issuing_country": "NG"}],
    documents=[{"type": "IDENTITY_DOCUMENT", "side": "FRONT", "url": "https://..."}],
    account=["USD"],
    idempotency_key="customer_account_001-create-1",  # reuse it when retrying
)

client.customers.get("customer_account_001")
```

Payaza downloads each document from its `url` during the request, so the URL must be public HTTPS. Send the same `customer_reference` again to update a customer, for example when the status is `ACTION_REQUIRED`.

### Webhooks

Payaza signs each webhook body with HMAC-SHA512 and sends the Base64 digest in the `x-payaza-signature` header. Verify it against the **raw** request body, using your webhook secret as shown on the dashboard (not Base64-encoded):

```python
from payaza import verify_signature

def handle(raw_body: bytes, signature: str, secret: str) -> None:
    if not verify_signature(raw_body, signature, secret):
        raise PermissionError("invalid webhook signature")
```

### Error handling

```python
from payaza import PayazaAPIError, PayazaAuthError, PayazaNetworkError

try:
    client.payment_links.list(page=1, size=10)
except PayazaAuthError as e:     # HTTP 401: wrong key, or key doesn't match environment
    print(e.message)
except PayazaAPIError as e:      # any other non-2xx response
    print(e.status_code, e.response)
except PayazaNetworkError as e:  # timeout, DNS failure, connection error
    print(e.message)
```

All three inherit from `PayazaError`, so you can catch that alone instead. `PayazaAuthError` is **not** a subclass of `PayazaAPIError`. Checks the SDK runs before sending a request, such as an invalid `customer_reference` or `fee_bearer_type`, raise `ValueError`.

---

## Resources

| Resource | Methods |
|----------|---------|
| `client.collections` | Card charge (optional NGN PIN), card transaction/refund status, Apple/Google Pay initiate |
| `client.momo_collections` | MoMo/XOF/ZAR/SLE process collection, status, XOF OTP, sandbox funding |
| `client.virtual_accounts` | Dynamic/static VA (NGN, GHS), KES static VA and creation status, VA status, fund test VA (sandbox), collection status by transaction or merchant reference |
| `client.customers` | vIBAN customers: create/update (KYC and account request), get, list |
| `client.payment_links` | Create, update, activate, deactivate, list, list transactions |
| `client.payouts` | Initiate transfer (single or multiple beneficiaries, optional signing) |
| `client.transactions` | Transfer status |
| `client.accounts` | Main account details (balances, `payazaAccountReference`), account name enquiry |
| `client.misc` | Bank codes by currency |
| `client.refunds` | Initiate refund, refund history, chargeback requests, accept/reject chargeback, chargeback history |
| `client.auth_capture` | Authorize, capture, void, get/list authorizations |
| `client.sub_accounts` | Create sub-account, view sub-account |
| `client.split_settlements` | Create, list, update, delete split accounts |
| `client.subscriptions` | Plans, subscriptions, pause/resume/cancel/change plan, charge now/custom charge, charge and event history, upcoming charges, invoices |
| `client.branches` | List merchant branches |
| `client.report_preferences` | Get/set automated transaction report preferences |

### Headers the SDK sends for you

| Header | Sent on |
|--------|---------|
| `Authorization: Payaza <base64-key>` | Every request |
| `X-TenantID: test \| live` | Transfers, account enquiry, bank codes, sub-accounts, split settlements, vIBAN, MoMo collections |
| `X-ProductID: app` | MoMo / XOF / ZAR / SLE collections only |
| `Idempotency-Key` | vIBAN customer create/update (random unless you pass `idempotency_key=`) |
| `is_encrypted: false` | Transaction reporting (pass `is_encrypted=True` to change) |

See Payaza's [authentication guide](https://docs.payaza.africa/guides/authentication) for details.

---

## Deprecations

Payaza no longer documents these endpoints. They still work in 1.x but emit a `DeprecationWarning`, and may be removed in 2.0:

- `client.eur_accounts` (all methods). Use `client.customers` for EUR, USD and GBP accounts.
- `client.collections.tokenize_card()`, `charge_card_with_token()`, `list_tokens()`, `delete_token()`
- `client.collections.check_3ds_availability()`. Card Charge now returns `do3dsAuth` directly.

## Known issues

- **Report preferences**: Payaza's sandbox returns `401 Session expired` for API-key requests to `client.report_preferences`, although the API reference says API keys are accepted.
- **Virtual account providers**: 78 Finance (`1067`), FBNBank Ghana (`1241`) and Choice MFB Kenya (`1678`, KES) must be enabled for your merchant account. Otherwise Payaza returns *"The virtual account provider you specified does not exist"*. Globus (`140`) and Fidelity (`117`) work in sandbox.

---

## Examples

There's a runnable script for every resource in [`examples/`](examples/). The scripts read your key from a `.env` file:

```bash
pip install python-dotenv
echo 'PAYAZA_API_KEY=your-test-key' > .env
python examples/payment_links.py
```

`examples/viban_customers.py` also needs `VIBAN_DOCUMENT_URL` (a public image URL) to register a customer.

---

## Development

```bash
git clone https://github.com/0xAfterSnow/payaza-python
cd payaza-python
pip install -e ".[dev]"
pytest --cov=payaza
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [CHANGELOG](CHANGELOG.md). PRs are welcome; please open an issue first to discuss larger changes.

---

## Disclaimer

This is an **unofficial** SDK and is not affiliated with or endorsed by Payaza Africa Limited. Endpoints and request shapes follow the public documentation at [docs.payaza.africa](https://docs.payaza.africa); check the official docs if something behaves differently.

## License

MIT © Shagbaor Agber
