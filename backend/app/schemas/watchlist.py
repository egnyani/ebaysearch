from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


WatchlistCondition = Literal[
    "new",
    "open_box",
    "certified_refurbished",
    "seller_refurbished",
    "used",
    "parts_only",
]


class WatchlistBase(BaseModel):
    name: str = Field(min_length=1)
    raw_query: str = Field(min_length=1)
    search_query: str = Field(min_length=1)
    max_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    desired_condition: WatchlistCondition | None = None
    min_seller_feedback_percent: Decimal = Field(
        default=Decimal("98.00"),
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    min_seller_feedback_count: int = Field(default=100, ge=0)
    is_active: bool = True

    @field_validator("name", "raw_query", "search_query")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.strip().upper()


class WatchlistCreate(WatchlistBase):
    """Payload for creating a saved eBay monitoring rule."""


class WatchlistUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1)
    raw_query: str | None = Field(default=None, min_length=1)
    search_query: str | None = Field(default=None, min_length=1)
    max_price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    desired_condition: WatchlistCondition | None = None
    min_seller_feedback_percent: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    min_seller_feedback_count: int | None = Field(default=None, ge=0)
    is_active: bool | None = None

    @field_validator("name", "raw_query", "search_query")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_optional_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.strip().upper()

    @model_validator(mode="after")
    def require_update_field(self) -> WatchlistUpdate:
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        return self


class WatchlistResponse(WatchlistBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    parsed_filters: dict[str, Any] | None = None
    last_checked_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
