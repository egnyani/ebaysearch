from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.watchlist import WatchlistCondition


ListingStatus = Literal["active", "ended", "unavailable", "unknown"]
BuyingOption = Literal["FIXED_PRICE", "AUCTION", "BEST_OFFER"]


class EbaySearchInput(BaseModel):
    """Watchlist-friendly search inputs for eBay Browse API calls."""

    keyword: str = Field(min_length=1)
    max_price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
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
    buying_options: list[BuyingOption] = Field(
        default_factory=lambda: ["FIXED_PRICE", "AUCTION"]
    )
    require_item_location_country: bool = True
    item_location_country: str = Field(default="US", min_length=2, max_length=2)
    allow_import_charges: bool = False
    limit: int = Field(default=25, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @field_validator("keyword")
    @classmethod
    def strip_keyword(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("item_location_country")
    @classmethod
    def normalize_item_location_country(cls, value: str) -> str:
        return value.strip().upper()


class NormalizedEbayListing(BaseModel):
    """Internal listing shape used by later watchlist processing."""

    ebay_item_id: str
    title: str
    listing_url: str
    price: Decimal
    currency: str
    condition: str | None = None
    seller_username: str
    seller_feedback_percent: Decimal
    seller_feedback_count: int
    listing_status: ListingStatus = "active"
    buying_options: list[str] = Field(default_factory=list)
    item_location_country: str | None = None
    item_location_region: str | None = None
    current_bid: Decimal | None = None
    current_bid_currency: str | None = None
    bid_count: int | None = None
    shipping_cost: Decimal | None = None
    shipping_currency: str | None = None
    import_charges: Decimal | None = None
    import_charges_currency: str | None = None
    has_import_charges: bool = False
    image_url: str | None = None
    raw_condition: str | None = None


class EbaySearchResult(BaseModel):
    query: EbaySearchInput
    total: int | None = None
    limit: int
    offset: int
    listings: list[NormalizedEbayListing]
