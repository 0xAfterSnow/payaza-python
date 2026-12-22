# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.1] - 2026-12-22

Documentation-only release. No code changes.

### Changed
- README rewritten for 1.1.0: usage sections for transfers, virtual accounts, payment links, vIBANs and webhooks; new error handling section; deprecations and known issues listed separately. Republished so the PyPI project page shows it

## [1.1.0] - 2026-12-24

Brings the SDK back in line with the Payaza API reference as of December 2026.

### Added
- `PaymentLinks` resource (`client.payment_links`): `create()`, `update()`, `activate()`, `deactivate()`, `list()`, `list_transactions()`
- `Customers` resource (`client.customers`), the vIBAN API: `create_or_update()`, `get()`, `list()`. Sends `X-TenantID` and an `Idempotency-Key` on create (pass `idempotency_key=` for safe retries). Rejects a `customer_reference` that is not 16–64 characters of letters, digits, `.`, `_`, `:` or `-`, before calling the API
- `ReportPreferences` resource (`client.report_preferences`): `get()`, `set()`
- `VirtualAccounts.create_kes_static_virtual_account()` and `get_kes_virtual_account_status()` for KES static accounts (Choice Microfinance Bank Kenya, `bank_code="1678"`)
- GHS virtual accounts (FBNBank Ghana, `bank_code="1241"`), dynamic and static
- `payaza.resources.base.deprecated` decorator
- Examples for payment links, KES virtual accounts, vIBAN customers and report preferences

### Changed
- `create_static_virtual_account()`: `bvn`, `bvn_validated` and `customer_phone_number` are now optional, so GHS accounts can be created without a BVN. NGN banks still need a BVN
- `create_dynamic_virtual_account()`: `customer_phone_number` is now optional, matching the API reference
- Docstrings and README note that Transfer and vIBAN APIs need your server IP whitelisted in live mode
- Virtual account examples use Globus (`140`) instead of 78 Finance (`1067`), which is not enabled in every sandbox

### Known issues
- `client.report_preferences` gets `401 Session expired` from Payaza's sandbox for API-key requests, although the API reference says API keys are accepted
- 78 Finance (`1067`), FBNBank Ghana (`1241`) and the KES provider (`1678`) must be enabled for your merchant account. Otherwise Payaza returns "The virtual account provider you specified does not exist"

### Deprecated
- `client.eur_accounts` (all methods). Removed from the Payaza API reference. Use `client.customers` for EUR, USD and GBP accounts
- `Collections.tokenize_card()`, `charge_card_with_token()`, `list_tokens()`, `delete_token()`, `check_3ds_availability()`. Removed from the Payaza API reference

## [1.0.0] - 2026-09-21

First complete release. Covers every operation in the public Payaza API reference, plus webhook verification and signed transfers.

### Added
- Webhook helpers `sign_payload()` and `verify_signature()` — HMAC-SHA512, Base64, matching `x-payaza-signature`
- Optional `X-Payaza-Signature` on `payouts.initiate_payout()` via `secret_key` or `Payaza(payout_secret_key=...)`. The signature is computed over the exact JSON body
- `Collections.charge_card(pin=...)` for NGN card PIN
- `Misc` resource: `get_bank_codes(currency_code)`
- `Accounts.view_main_accounts()` — View Payaza Account Details (balances, `payazaAccountReference`, virtual accounts)
- Virtual Accounts completion:
  - `fund_test_virtual_account()` (sandbox only)
  - `get_transaction_status(transaction_reference)`
  - `get_transaction_status_by_merchant_reference(merchant_reference)`
- `MomoCollections` resource (`client.momo_collections`):
  - `process_collection()` — MoMo / XOF / ZAR / SLE
  - `get_transaction_status()`
  - `process_otp()` — XOF Orange OTP
  - `fund_test_collection()` — sandbox funding
- `Refunds` resource (`client.refunds`):
  - `initiate_refund()`, `fetch_refund_history()`
  - `list_chargeback_requests()`, `accept_or_reject_chargeback()`, `fetch_chargeback_history()`
- `AuthCapture` resource (`client.auth_capture`):
  - `authorize()`, `capture()`, `void()`
  - `get_authorization()`, `list_authorizations()`
- `SubAccounts` resource (`client.sub_accounts`):
  - `create()`, `view()`
- `SplitSettlements` resource (`client.split_settlements`):
  - `create()`, `list()`, `update()`, `delete()`
- `EurAccounts` resource (`client.eur_accounts`):
  - `list_acceptable_ids()`
  - `request_user_subaccount()`, `request_corporate_subaccount()`
  - `list_requests()`, `get_request()`
  - `list_subaccounts()`
- `Branches` resource (`client.branches`):
  - `list()` — fetch all merchant branches
- `Subscriptions` resource (`client.subscriptions`):
  - Plans: `create_plan()`, `list_plans()`, `get_plan()`, `update_plan()`
  - Subscriptions: `create()`, `get()`, `list()`
  - Lifecycle: `cancel()`, `pause()`, `resume()`, `change_plan()`
  - Charges: `charge_now()`, `charge_custom()`
  - History: `list_charges()`, `list_events()`, `upcoming_charges()`
  - Invoices: `list_invoices()`, `get_invoice()`
- Client helpers: `tenant_id`, `tenant_headers()`, `product_headers()` (per Payaza required-headers table)
- `client.patch()` used by subscription lifecycle/plan updates
- Examples for bank codes, main accounts, VA, MoMo, refunds, auth-capture, sub-accounts, split settlements, EUR accounts, branches, subscriptions
- Tests covering the above resources and client helpers

### Fixed
- Virtual account creation posts to `/merchant-collection/merchant/virtual_account/generate_virtual_account` (no trailing slash)
- Dynamic virtual account `transaction_amount`, `expires_in_minutes`, and `has_amount_validation` are sent as strings, matching the docs
- `auth_capture.authorize()` requires `authorization_redirect_url`, which the API marks required
- Payout `sender` is nested inside each `payout_beneficiaries` item (matches API docs), not on `service_payload`
- Top-level `sender` is optional and only applied when a beneficiary does not already define `sender`
- HTTP methods consistently merge default auth headers with per-request extras

### Changed
- Documented that `X-TenantID` / `X-ProductID` are **not** sent on every request — only where docs require them
- Removed empty unused `wallets` resource stub
- README rewritten to match implemented surface and auth header rules

## [0.1.0] - 2026-02-21

### Added
- Initial release
- `Collections` resource: mobile payment initiate, card charge, 3DS check, transaction/refund status, tokenization
- `Payouts` resource: initiate transfer
- `VirtualAccounts` resource: create static/dynamic, get status
- `Accounts` resource: account name enquiry
- `Transactions` resource: transfer status query
- Sandbox mode via `sandbox=True` (drives `X-TenantID` when a resource needs it)
- Custom exception hierarchy: `PayazaError`, `PayazaAPIError`, `PayazaAuthError`, `PayazaNetworkError`, `PayazaValidationError`
