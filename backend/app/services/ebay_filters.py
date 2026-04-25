from __future__ import annotations

from decimal import Decimal

from app.schemas.ebay import EbaySearchInput, NormalizedEbayListing


BROAD_EBAY_CONDITIONS = {
    "new": "NEW",
    "used": "USED",
}


def build_ebay_filter(search: EbaySearchInput) -> str | None:
    filters: list[str] = []

    if search.max_price is not None:
        filters.append(f"price:[..{_format_decimal(search.max_price)}]")
        filters.append(f"priceCurrency:{search.currency}")

    ebay_condition = BROAD_EBAY_CONDITIONS.get(search.desired_condition or "")
    if ebay_condition is not None:
        filters.append(f"conditions:{{{ebay_condition}}}")

    if search.buying_options:
        filters.append(f"buyingOptions:{{{'|'.join(search.buying_options)}}}")

    if search.require_item_location_country:
        filters.append(f"itemLocationCountry:{search.item_location_country}")

    return ",".join(filters) or None


def apply_backend_filters(
    listings: list[NormalizedEbayListing],
    search: EbaySearchInput,
) -> list[NormalizedEbayListing]:
    return [listing for listing in listings if listing_matches_backend_filters(listing, search)]


def listing_matches_backend_filters(
    listing: NormalizedEbayListing,
    search: EbaySearchInput,
) -> bool:
    if search.max_price is not None and listing.price > search.max_price:
        return False
    if listing.currency != search.currency:
        return False
    if listing.seller_feedback_percent < search.min_seller_feedback_percent:
        return False
    if listing.seller_feedback_count < search.min_seller_feedback_count:
        return False
    if search.desired_condition is not None and listing.condition != search.desired_condition:
        return False
    if search.buying_options and not set(listing.buying_options).intersection(
        search.buying_options
    ):
        return False
    if (
        search.require_item_location_country
        and listing.item_location_country != search.item_location_country
    ):
        return False
    if not search.allow_import_charges and listing.has_import_charges:
        return False
    return True


def _format_decimal(value: Decimal) -> str:
    return format(value.normalize(), "f")
