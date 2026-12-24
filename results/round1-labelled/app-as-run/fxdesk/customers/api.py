"""Public interface of the customers module."""

from fxdesk.customers import _store


class UnknownCustomerError(KeyError):
    pass


def get_customer(customer_id):
    try:
        return dict(_store.CUSTOMERS[customer_id], id=customer_id)
    except KeyError:
        raise UnknownCustomerError(customer_id) from None


def get_discount(customer_id):
    return _store.TIER_DISCOUNT[get_customer(customer_id)["tier"]]
