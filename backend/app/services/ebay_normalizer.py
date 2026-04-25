from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from app.schemas.ebay import NormalizedEbayListing


CONDITION_MAP = {
    "new": "new",
    "brand new": "new",
    "new with tags": "new",
    "new without tags": "new",
    "open box": "open_box",
    "certified refurbished": "certified_refurbished",
    "seller refurbished": "seller_refurbished",
    "used": "used",
    "pre-owned": "used",
    "for parts or not working": "parts_only",
}


def normalize_search_response(raw_response: dict[str, Any]) -> list[NormalizedEbayListing]:
    listings: list[NormalizedEbayListing] = []
    for item in raw_response.get("itemSummaries", []) or []:
        normalized = normalize_item_summary(item)
        if normalized is not None:
            listings.append(normalized)
    return listings


def normalize_item_summary(item: dict[str, Any]) -> NormalizedEbayListing | None:
    item_id = _string_or_none(item.get("itemId") or item.get("legacyItemId"))
    title = _string_or_none(item.get("title"))
    url = _string_or_none(item.get("itemWebUrl") or item.get("itemAffiliateWebUrl"))
    price = _price_amount(item.get("price") or item.get("currentBidPrice"))
    currency = _price_currency(item.get("price") or item.get("currentBidPrice"))
    current_bid = _price_amount(item.get("currentBidPrice"))
    current_bid_currency = _price_currency(item.get("currentBidPrice"))
    seller = item.get("seller") or {}
    seller_username = _string_or_none(seller.get("username"))
    seller_feedback_percent = _decimal_or_none(seller.get("feedbackPercentage"))
    seller_feedback_count = _int_or_none(seller.get("feedbackScore"))

    if None in (
        item_id,
        title,
        url,
        price,
        currency,
        seller_username,
        seller_feedback_percent,
        seller_feedback_count,
    ):
        return None

    raw_condition = _string_or_none(item.get("condition"))
    return NormalizedEbayListing(
        ebay_item_id=item_id,
        title=title,
        listing_url=url,
        price=price,
        currency=currency,
        condition=normalize_condition(raw_condition),
        seller_username=seller_username,
        seller_feedback_percent=seller_feedback_percent,
        seller_feedback_count=seller_feedback_count,
        listing_status=_listing_status(item),
        buying_options=_string_list(item.get("buyingOptions")),
        item_location_country=_location_country(item.get("itemLocation")),
        item_location_region=_location_region(item.get("itemLocation")),
        current_bid=current_bid,
        current_bid_currency=current_bid_currency,
        bid_count=_int_or_none(item.get("bidCount")),
        image_url=_image_url(item.get("image")),
        raw_condition=raw_condition,
    )


def enrich_listing_with_item_detail(
    listing: NormalizedEbayListing,
    item_detail: dict[str, Any],
) -> NormalizedEbayListing:
    shipping = _first_shipping_option(item_detail.get("shippingOptions"))
    import_charges = _price_amount(shipping.get("importCharges") if shipping else None)
    import_charges_currency = _price_currency(shipping.get("importCharges") if shipping else None)
    shipping_cost = _price_amount(shipping.get("shippingCost") if shipping else None)
    shipping_currency = _price_currency(shipping.get("shippingCost") if shipping else None)
    current_bid = _price_amount(item_detail.get("currentBidPrice")) or listing.current_bid
    current_bid_currency = (
        _price_currency(item_detail.get("currentBidPrice")) or listing.current_bid_currency
    )

    return listing.model_copy(
        update={
            "buying_options": _string_list(item_detail.get("buyingOptions"))
            or listing.buying_options,
            "item_location_country": _location_country(item_detail.get("itemLocation"))
            or listing.item_location_country,
            "item_location_region": _location_region(item_detail.get("itemLocation"))
            or listing.item_location_region,
            "current_bid": current_bid,
            "current_bid_currency": current_bid_currency,
            "bid_count": _int_or_none(item_detail.get("bidCount")) or listing.bid_count,
            "shipping_cost": shipping_cost,
            "shipping_currency": shipping_currency,
            "import_charges": import_charges,
            "import_charges_currency": import_charges_currency,
            "has_import_charges": import_charges is not None and import_charges > 0,
        }
    )


def normalize_condition(condition: str | None) -> str | None:
    if condition is None:
        return None
    return CONDITION_MAP.get(condition.strip().lower())


def _listing_status(item: dict[str, Any]) -> str:
    availability = item.get("estimatedAvailabilities") or []
    statuses = {
        str(entry.get("estimatedAvailabilityStatus", "")).upper()
        for entry in availability
        if isinstance(entry, dict)
    }
    if "OUT_OF_STOCK" in statuses:
        return "unavailable"
    return "active"


def _price_amount(price: dict[str, Any] | None) -> Decimal | None:
    if not isinstance(price, dict):
        return None
    try:
        return Decimal(str(price["value"]))
    except (KeyError, InvalidOperation):
        return None


def _price_currency(price: dict[str, Any] | None) -> str | None:
    if not isinstance(price, dict):
        return None
    currency = _string_or_none(price.get("currency"))
    if currency is None:
        return None
    return currency.upper()


def _image_url(image: dict[str, Any] | None) -> str | None:
    if not isinstance(image, dict):
        return None
    return _string_or_none(image.get("imageUrl"))


def _location_country(location: dict[str, Any] | None) -> str | None:
    if not isinstance(location, dict):
        return None
    country = _string_or_none(location.get("country"))
    if country is None:
        return None
    return country.upper()


def _location_region(location: dict[str, Any] | None) -> str | None:
    if not isinstance(location, dict):
        return None
    return _string_or_none(location.get("stateOrProvince") or location.get("postalCode"))


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip().upper() for item in value if str(item).strip()]


def _first_shipping_option(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, list) or not value:
        return None
    first = value[0]
    if not isinstance(first, dict):
        return None
    return first


def _string_or_none(value: Any) -> str | None:
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def _decimal_or_none(value: Any) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return None


def _int_or_none(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
