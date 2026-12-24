from datetime import datetime, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from shared.contracts import (
    TransactionChannel,
    TransactionEvent,
    TransactionStatus,
)

def valid_event(**overrides) -> dict:

    event = {
        "transaction_id": "txn-001",
        "customer_id": "cust-001",
        "account_id": "acct-001",
        "occurred_at": datetime(2026, 12, 17, 10, 0, tzinfo=timezone.utc),
        "amount": Decimal("1250.50"),
        "currency": "INR",
        "channel": TransactionChannel.MOBILE,
        "merchant_category": "GROCERY",
        "country_code": "IN",
        "device_id": "device-001",
        "transaction_status": TransactionStatus.SUCCESS,
    }
    event.update(overrides)
    return event


def test_valid_transaction_event_normalizes_timestamp_and_currency():
    event = TransactionEvent(**valid_event(currency="inr"))

    assert event.currency == "INR"
    assert event.occurred_at.tzinfo == timezone.utc
    assert event.amount == Decimal("1250.50")


@pytest.mark.parametrize("field", ["transaction_id", "customer_id", "account_id", "device_id"])
def test_required_identifiers_cannot_be_blank(field):
    with pytest.raises(ValidationError):
        TransactionEvent(**valid_event(**{field: "  "}))


def test_transaction_event_rejects_naive_timestamp():
    with pytest.raises(ValidationError, match="timezone"):
        TransactionEvent(**valid_event(occurred_at=datetime(2026, 12, 17, 10, 0)))


def test_transaction_event_rejects_non_inr_currency():
    with pytest.raises(ValidationError, match="INR"):
        TransactionEvent(**valid_event(currency="USD"))


def test_transaction_event_rejects_negative_amount_and_unknown_fields():
    with pytest.raises(ValidationError):
        TransactionEvent(**valid_event(amount=Decimal("-1")))

    with pytest.raises(ValidationError):
        TransactionEvent(**valid_event(unexpected="not allowed"))
