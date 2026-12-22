# SMSPVA Python SDK

[![CI](https://github.com/SMSPVA/smspva-python/actions/workflows/ci.yml/badge.svg)](https://github.com/SMSPVA/smspva-python/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/SMSPVA/smspva-python/blob/main/LICENSE)

Official Python client for [SMSPVA](https://smspva.com/), a service for receiving verification SMS, renting phone numbers and renting private email addresses. Integrate these APIs into Python applications with synchronous **SMSPVA** and asynchronous **AsyncSMSPVA** clients.

Requires Python 3.10 or later. Includes typed parameters and response dictionaries.

## Installation

```sh
python -m pip install smspva-sdk
# Or pin this release:
python -m pip install smspva-sdk==0.3.0
```

## API coverage

The SDK provides 62 methods across three APIs:

| API | Methods | Use it to |
| --- | --- | --- |
| Activation V2 | 20 | Request a number, check availability and receive verification SMS. |
| Rental | 23 | Manage [phone number rentals](https://smspva.com/rent) and retrieve messages for existing orders. |
| Private Email | 14 | Check providers and services, manage [private email rentals](https://smspva.com/rent-mail.html), and read incoming messages. |

Country, service and provider lists come from the live API. Availability and prices can change. Alternative API is not included.

## Quickstart

[Sign in to your SMSPVA account](https://smspva.com/signin.html) and open **Profile and ApiKey** from the account menu. Set the key as the **SMSPVA_API_KEY** environment variable before running a protected request. Keep it on your server and out of source control.

The examples below read your balance and reference data; they do not create an order.

### Synchronous client

```python
import os
from smspva import SMSPVA

with SMSPVA(os.environ["SMSPVA_API_KEY"]) as client:
    print(client.activation.get_balance())
    print(client.rental.get_countries())
    print(client.email.get_providers())
```

### Asynchronous client

```python
import asyncio
import os
from smspva import AsyncSMSPVA

async def main():
    async with AsyncSMSPVA(os.environ["SMSPVA_API_KEY"]) as client:
        result = await client.activation.get_balance()
        print(result)

asyncio.run(main())
```

Use the client as a context manager, or call `close()` / `await aclose()` yourself. Async uses HTTPX `AsyncClient`, not worker threads.

## Requests and results

- Activation V2 sends the key in the `apikey` header. Rental and Email use the `apikey` query parameter. Public methods send no key or cookies. Optional-key rental methods use the client key unless you pass `use_api_key=False`.
- Returned dictionaries preserve wire field names and values, including string prices, timestamps, and IDs. Types follow the source schemas; a field not marked required remains optional.
- `is_pending(result)` recognises Activation SMS HTTP 202 / `SMS_NOT_YET_RECEIVED`. `is_no_stock(result)` recognises Email creation `status=2`. Both return the original response instead of raising a generic error.
- All documented optional parameters are available, including `partnerkey`, `partner_key`, `provider`, `extend`, pagination and search. Query and path values are encoded. Email `pcode=None` or `pcode=""` is omitted entirely.
- `rental.get_multi_service_count` requires explicit `dtype` and `dcount` because the docs warn that backend defaults are unreliable. The wire method remains `get_count_multi`.

```python
# Public reference data, without an API key.
with SMSPVA() as client:
    services = client.email.get_data(pcode="CODE_FROM_GET_PROVIDERS")
```

Paid example (run only when you intend to create a rental):

```python
from smspva import is_no_stock

with SMSPVA(os.environ["SMSPVA_API_KEY"]) as client:
    result = client.email.create_order(
        scode="CODE_FROM_GET_DATA", dtype="week", dcount=1
    )
    if is_no_stock(result):
        print("No mailbox available; refresh counts before trying again.")
    else:
        print(result)
```

## Waiting for SMS

Save an expiry once when the number is created. `wait_for_sms` polls only Receive SMS, never creates another order, and stops on terminal errors, expiry or a transport failure. A new SMS retrieval can trigger payment.

```python
import time

# number_result is the successful response from your own get_number request.
expires_at = time.time() + number_result["data"]["orderExpireIn"]
result = client.activation.wait_for_sms(
    orderid=number_result["data"]["orderId"], expires_at=expires_at
)
```

Use `await client.activation.wait_for_sms(...)` with `AsyncSMSPVA`. The helper waits at least five seconds between pending responses; this is a helper policy, not a claim about an API-wide rate limit. Request deadlines are bounded by the saved expiry. HTTPX timeouts apply to individual network operations; the async polling helper also enforces an overall remaining deadline.

## Errors and timeouts

`ApiError` retains `family`, `operation`, `http_status`, `code` and the original `response`. `ProtocolError` means the body was not a usable JSON envelope. `TransportError` and `RequestTimeoutError` mean the request outcome may be unknown (`outcome_unknown` for state-changing/paid methods). No requests are retried automatically; inspect current orders before repeating a paid operation.

Exception messages omit request URLs and keys. Query credentials may still appear if you enable HTTPX request logging; redact those logs. Do not put account keys in browser code.

The default timeout is 30 seconds per HTTPX network operation. Override at client construction or per call with `timeout=...`. Advanced transports, proxies and test doubles can be supplied through `transport=httpx.HTTPTransport(...)` or `httpx.AsyncHTTPTransport(...)`; environment proxies/cookies are not inherited. Redirects are never followed.

The generated method index is in `METHODS.md`. Response TypedDicts and input aliases are available in `smspva.types`; the package includes `py.typed`.

## Development

To build from source and run the local checks:

```sh
git clone https://github.com/SMSPVA/smspva-python.git
cd smspva-python
python -m pip install -e . build mypy
python -m unittest discover -s tests -v
python -m mypy
python -m build
```

Tests use synthetic fixtures and local transports; they do not buy numbers or call the production API.

## Documentation and support

Read the [SMSPVA API documentation](https://docs.smspva.com/) for endpoint parameters, response codes and the activation, rental and email workflows. The [method index](https://github.com/SMSPVA/smspva-python/blob/main/METHODS.md) maps every SDK method to its API operation.

For account, billing or service questions, visit the [SMSPVA help center](https://smspva.com/help.html). Report SDK bugs through this repository's issues, without API keys or private message content.

## License

MIT. See [LICENSE](https://github.com/SMSPVA/smspva-python/blob/main/LICENSE).

## Compact number counts and operator ratings

Using an already configured client:

```python
all_counts = client.activation.get_all_number_counts_compact()
ua_counts = client.activation.get_country_number_counts_compact(country="ua")

# With an AsyncSMSPVA client:
async def read_counts(async_client):
    all_counts = await async_client.activation.get_all_number_counts_compact()
    ua_counts = await async_client.activation.get_country_number_counts_compact(country="ua")
    return all_counts, ua_counts
```

Both requests use GET and the account API key in the `apikey` header. Country codes are case-insensitive; an unknown country returns `data: []`. No extra query parameters are required. Results are cached by the API for 60 seconds, independently for all countries and for each country.

The SDK preserves `Operator`, `Country`, `Services`, `Rating` and `ServiceRatings` exactly as returned, including negative counts and missing or invalid ratings. It does not insert computed rating fields. For non-`Donor*` operators, the effective rating is 1. For `Donor*` operators, use a service rating if it is an integer from 1 to 10, then a valid overall rating; otherwise the rating is undefined. Lower is better.

## Receive another SMS on a previously used number

Call the Activation methods in this order: `repeat_number`, `get_phone_status`, `start_sms`, `receive_sms`. Use a number previously paid for on the same service and carry the new order ID through the remaining calls. Request a new code in the target service after starting SMS reception.

HTTP 202 with NUMBER_NOT_READY includes retryAfter in seconds. For PHONE_NOT_READY, wait five seconds. Wait 30 seconds between SMS checks while the order is active. Receiving a new paid SMS can incur a charge. If the number request has an uncertain outcome, inspect current orders before retrying.

## Rental pricing and partial results

The SDK includes `client.rental.get_prolong_price` to quote an active rental extension before paying. Send the order `id` and actual number of `days`; read `data.price` in USD. The quote does not extend the rental. See the [extension price reference](https://docs.smspva.com/en/docs/rental/prolong-price/).

Use optional `operator_prices=1` with countries-by-service or data-by-provider calls to request operator tariffs. Price entries do not imply stock; inspect the corresponding counts. `catalogue_rate` can be absent when no operator has stock. Multi-service creation can return order objects and error strings in the same `data` array even when `status=1`: inspect each item and do not retry the whole purchase automatically. Responses preserve the API values, including string or integer `until` fields.

## Rental numbers with voice calls

Check stock for the country and duration you plan to rent. This example only reads availability.

```python
stock = client.rental.get_count_with_providers(country="UK", dtype="week", dcount=1, voicecount=1)
```

With the async client, await the same method. With `voicecount=1`, the result includes `AmountVoice` per operator. Subtract it from `Amount` for SMS-only stock. A missing operator in the voice breakdown counts as zero. The other rental catalogs use `voiceCount`.

For single or multi-service creation, omit `voice` or use `0` for any number, `-1` for SMS only, and `1` for SMS and calls. Service restrictions apply even when stock is positive. One unsupported service rejects the entire voice request. Check the assigned number in `orders` where `voice` can be true, false or null (unknown). Rental modes differ from Activation V2.

## Full Number Exclusive (opt5001)

Rental catalogs and stock totals exclude `opt5001` by default. Set `exclusive=1` to include it where available. This example checks prices for two weeks in the UK without placing an order.

```python
catalog = client.rental.get_data_with_providers(
    country="UK", dtype="week", dcount=2, operator_prices=1, exclusive=1
)
```

Use `operator_prices[provider].total_price` for your chosen provider. The first seven days use the `opt5001` rate. From day eight, the `opt5000` rate applies for that country and provider. Extensions and restorations always use that rate and keep the exclusive benefits. Multiplying `price_day` by the full duration can overstate the price.

For `get_country_by_service` and `create`, specify `service=opt5001` directly. Neither requires `exclusive`. The paid `create_multi` operation accepts neither `opt5000` nor `opt5001` in any mode.
