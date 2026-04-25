from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.schemas.ebay import NormalizedEbayListing
from app.services.watchlist_store import WatchlistRecord


@dataclass(frozen=True, slots=True)
class ListingScore:
    score: Decimal
    reason: str


def score_listing(watchlist: WatchlistRecord, listing: NormalizedEbayListing) -> ListingScore:
    """Small MVP scoring function for already-filtered listings."""

    score = Decimal("60")
    reasons: list[str] = []

    effective_price = listing.current_bid or listing.price
    if watchlist.max_price > 0:
        savings_ratio = (watchlist.max_price - effective_price) / watchlist.max_price
        if savings_ratio >= Decimal("0.30"):
            score += Decimal("20")
            reasons.append("well under target price")
        elif savings_ratio >= Decimal("0.10"):
            score += Decimal("12")
            reasons.append("under target price")
        elif savings_ratio >= Decimal("0"):
            score += Decimal("6")
            reasons.append("within target price")

    if listing.seller_feedback_percent >= Decimal("99"):
        score += Decimal("8")
        reasons.append("very strong seller rating")
    elif listing.seller_feedback_percent >= watchlist.min_seller_feedback_percent:
        score += Decimal("4")
        reasons.append("trusted seller rating")

    if listing.seller_feedback_count >= max(watchlist.min_seller_feedback_count * 5, 500):
        score += Decimal("6")
        reasons.append("high feedback count")

    if listing.shipping_cost == 0:
        score += Decimal("3")
        reasons.append("free shipping")

    if "AUCTION" in listing.buying_options:
        score += Decimal("2")
        reasons.append("auction supported")

    if listing.has_import_charges:
        score -= Decimal("20")

    bounded = min(max(score, Decimal("0")), Decimal("100"))
    reason = ", ".join(reasons[:3]) or "matches the saved watchlist filters"
    return ListingScore(score=bounded, reason=reason)
