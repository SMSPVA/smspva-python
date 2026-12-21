"""Static consumer checks; these functions never run as part of unit tests."""
from typing_extensions import assert_type

from smspva import SMSPVA, AsyncSMSPVA, is_no_stock, is_pending
from smspva.types import (
    ActivationPending,
    ActivationReceiveSmsResponse,
    EmailCreateOrderResponseVariant0,
    EmailCreateOrderResponseVariant1,
)


def consume_sync(client: SMSPVA) -> None:
    country_stock = client.rental.get_countries_by_service(service="opt20", dtype="week", voicecount=1)
    assert_type(country_stock["data"]["UK"]["voiceCount"], int | dict[str, int])
    assert_type(client.rental.get_orders()["data"][0]["voice"], bool | None)
    client.rental.create(country="UK", dtype="week", dcount=1, service="opt20", voice=-1)
    compact = client.activation.get_all_number_counts_compact()
    assert_type(compact["data"][0]["Services"]["opt20"], int)
    country = client.activation.get_country_number_counts_compact(country="ua")
    assert_type(country["data"][0]["Country"], str)
    order = client.email.create_order(scode="service-code", dtype="day", dcount=1)
    if is_no_stock(order):
        assert_type(order, EmailCreateOrderResponseVariant1)
    else:
        assert_type(order, EmailCreateOrderResponseVariant0)
        print(order["data"])

    sms = client.activation.receive_sms(orderid=1)
    if is_pending(sms):
        assert_type(sms, ActivationPending)
    else:
        assert_type(sms, ActivationReceiveSmsResponse)
        print(sms["data"])


async def consume_async(client: AsyncSMSPVA) -> None:
    compact = await client.activation.get_all_number_counts_compact()
    assert_type(compact["data"][0]["Services"]["opt20"], int)
    country = await client.activation.get_country_number_counts_compact(country="ua")
    assert_type(country["data"][0]["Country"], str)
    order = await client.email.create_order(scode="service-code", dtype="day", dcount=1)
    if not is_no_stock(order):
        assert_type(order, EmailCreateOrderResponseVariant0)
        print(order["data"])
    else:
        assert_type(order, EmailCreateOrderResponseVariant1)

    sms = await client.activation.receive_sms(orderid=1)
    if not is_pending(sms):
        assert_type(sms, ActivationReceiveSmsResponse)
        print(sms["data"])
    else:
        assert_type(sms, ActivationPending)
