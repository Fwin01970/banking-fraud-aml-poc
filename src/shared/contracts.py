
"""Versioned runtime contracts for the fraud and AML PoC."""

from datetime import datetime, timezone
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransactionChannel(StrEnum):
    """Supported transaction channels for the initial PoC."""

    ATM = "ATM"
    BRANCH = "BRANCH"
    MOBILE = "MOBILE"
    ONLINE = "ONLINE"
    POS = "POS"


class TransactionStatus(StrEnum):
    """Supported transaction statuses."""

    SUCCESS = "SUCCESS"
    DECLINED = "DECLINED"
    REVERSED = "REVERSED"


class TransactionEvent(BaseModel):
    """Validated transaction event shared by fraud and AML engines."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    schema_version: str = Field(default="transaction-event.v1", min_length=1)
    transaction_id: str = Field(min_length=1)
    customer_id: str = Field(min_length=1)
    account_id: str = Field(min_length=1)

    # Transfer relationship fields; optional for non-transfer transactions.
    sender_account_id: str | None = Field(default=None, min_length=1)
    receiver_account_id: str | None = Field(default=None, min_length=1)

    occurred_at: datetime
    amount: Decimal = Field(gt=Decimal("0"), max_digits=18, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    transaction_status: TransactionStatus

    channel: TransactionChannel
    merchant_category: str = Field(min_length=1)
    country_code: str = Field(default="IN", min_length=2, max_length=2)
    device_id: str = Field(min_length=1)

    @field_validator("occurred_at")
    @classmethod
    def require_utc_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")
        return value.astimezone(timezone.utc)

    @field_validator("currency")
    @classmethod
    def require_inr(cls, value: str) -> str:
        value = value.upper()
        if value != "INR":
            raise ValueError("the initial PoC supports INR only")
        return value

    @field_validator("country_code")
    @classmethod
    def normalize_country_code(cls, value: str) -> str:
        return value.upper()
