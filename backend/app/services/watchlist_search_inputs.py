from __future__ import annotations

from app.schemas.ebay import EbaySearchInput
from app.schemas.llm_parser import ParsedWatchlistFilters
from app.services.watchlist_store import WatchlistRecord


def build_search_input_from_filters(
    watchlist: WatchlistRecord,
    filters: ParsedWatchlistFilters,
    limit: int,
) -> EbaySearchInput:
    """Translate validated parser filters into eBay search inputs."""

    return EbaySearchInput(
        keyword=filters.keyword or watchlist.search_query,
        max_price=filters.max_price or watchlist.max_price,
        currency=watchlist.currency,
        desired_condition=filters.condition or watchlist.desired_condition,
        min_seller_feedback_percent=filters.seller_rating_min,
        min_seller_feedback_count=filters.min_feedback_count,
        buying_options=filters.buying_options,
        require_item_location_country=filters.item_location_preference == "US_ONLY",
        item_location_country="US",
        allow_import_charges=filters.allow_import_charges,
        limit=limit,
    )
