from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.ebay import BuyingOption
from app.schemas.watchlist import WatchlistCondition


ItemLocationPreference = Literal["US_ONLY", "ANY"]
Marketplace = Literal["EBAY_US"]
SortPreference = Literal["best_match", "price_low_to_high", "ending_soon", "newly_listed"]


class WatchlistParseRequest(BaseModel):
    raw_query: str = Field(min_length=1)

    @field_validator("raw_query")
    @classmethod
    def strip_raw_query(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class LLMWatchlistParseCandidate(BaseModel):
    """LLM-only output before backend defaults are applied."""

    model_config = ConfigDict(extra="forbid")

    raw_query: str
    keyword: str
    category: str | None = None
    max_price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    condition: WatchlistCondition | None = None
    seller_rating_min: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    min_feedback_count: int | None = Field(default=None, ge=0)
    marketplace: Marketplace | None = None
    item_location_preference: ItemLocationPreference | None = None
    allow_import_charges: bool | None = None
    buying_options: list[BuyingOption] | None = None
    sort_preference: SortPreference | None = None

    @field_validator("raw_query", "keyword")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class ParsedWatchlistFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_query: str
    keyword: str
    category: str | None = None
    max_price: Decimal | None = None
    condition: WatchlistCondition | None = None
    seller_rating_min: Decimal = Decimal("98.00")
    min_feedback_count: int = 100
    marketplace: Marketplace = "EBAY_US"
    item_location_preference: ItemLocationPreference = "US_ONLY"
    allow_import_charges: bool = False
    buying_options: list[BuyingOption] = Field(default_factory=lambda: ["FIXED_PRICE"])
    sort_preference: SortPreference = "best_match"


class WatchlistParseResponse(BaseModel):
    filters: ParsedWatchlistFilters
    raw_llm_response: dict | None = None
    used_backend_defaults: list[str] = Field(default_factory=list)
