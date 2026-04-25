from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from threading import Lock
from uuid import UUID, uuid4

from app.schemas.ebay import NormalizedEbayListing
from app.schemas.notification import AlertType, NotificationResult
from app.services.watchlist_store import WatchlistRecord


@dataclass(slots=True)
class ListingSeenRecord:
    id: UUID
    user_id: UUID
    watchlist_id: UUID
    ebay_item_id: str
    title: str
    listing_url: str
    price: Decimal
    currency: str
    condition: str | None
    seller_username: str
    seller_feedback_percent: Decimal
    seller_feedback_count: int
    listing_status: str
    first_seen_at: datetime
    last_seen_at: datetime
    last_price_change_at: datetime | None
    best_score: Decimal | None
    created_at: datetime
    updated_at: datetime


@dataclass(slots=True)
class AlertSentRecord:
    id: UUID
    user_id: UUID
    watchlist_id: UUID
    listing_seen_id: UUID
    ebay_item_id: str
    alert_type: AlertType
    price_at_alert: Decimal
    currency: str
    score: Decimal | None
    explanation: str | None
    telegram_message_id: str | None
    delivery_status: str
    error_message: str | None
    sent_at: datetime
    created_at: datetime


class ListingStateStore:
    """Temporary listing and alert state until Supabase persistence is wired."""

    def __init__(self) -> None:
        self._seen: dict[tuple[UUID, str], ListingSeenRecord] = {}
        self._alerts: list[AlertSentRecord] = []
        self._lock = Lock()

    def upsert_seen(
        self,
        watchlist: WatchlistRecord,
        listing: NormalizedEbayListing,
        score: Decimal | None = None,
    ) -> tuple[ListingSeenRecord, bool]:
        now = self._now()
        key = (watchlist.id, listing.ebay_item_id)
        with self._lock:
            existing = self._seen.get(key)
            if existing is None:
                record = ListingSeenRecord(
                    id=uuid4(),
                    user_id=watchlist.user_id,
                    watchlist_id=watchlist.id,
                    ebay_item_id=listing.ebay_item_id,
                    title=listing.title,
                    listing_url=listing.listing_url,
                    price=listing.current_bid or listing.price,
                    currency=listing.current_bid_currency or listing.currency,
                    condition=listing.condition,
                    seller_username=listing.seller_username,
                    seller_feedback_percent=listing.seller_feedback_percent,
                    seller_feedback_count=listing.seller_feedback_count,
                    listing_status=listing.listing_status,
                    first_seen_at=now,
                    last_seen_at=now,
                    last_price_change_at=None,
                    best_score=score,
                    created_at=now,
                    updated_at=now,
                )
                self._seen[key] = record
                return record, True

            current_price = listing.current_bid or listing.price
            if current_price != existing.price:
                existing.last_price_change_at = now
            existing.title = listing.title
            existing.listing_url = listing.listing_url
            existing.price = current_price
            existing.currency = listing.current_bid_currency or listing.currency
            existing.condition = listing.condition
            existing.seller_username = listing.seller_username
            existing.seller_feedback_percent = listing.seller_feedback_percent
            existing.seller_feedback_count = listing.seller_feedback_count
            existing.listing_status = listing.listing_status
            existing.last_seen_at = now
            existing.updated_at = now
            if score is not None and (existing.best_score is None or score > existing.best_score):
                existing.best_score = score
            return existing, False

    def next_alert_type(
        self,
        watchlist_id: UUID,
        ebay_item_id: str,
        current_price: Decimal,
        score: Decimal,
    ) -> AlertType | None:
        with self._lock:
            alerts = [
                alert
                for alert in self._alerts
                if alert.watchlist_id == watchlist_id
                and alert.ebay_item_id == ebay_item_id
                and alert.delivery_status == "sent"
            ]
            if not alerts:
                return "new_listing"
            lowest_alerted_price = min(alert.price_at_alert for alert in alerts)
            if current_price < lowest_alerted_price:
                return "better_price"
            best_alerted_score = max(
                (alert.score for alert in alerts if alert.score is not None),
                default=None,
            )
            if best_alerted_score is not None and score >= best_alerted_score + Decimal("10"):
                return "stronger_listing"
            return None

    def record_alert(
        self,
        watchlist: WatchlistRecord,
        listing_seen: ListingSeenRecord,
        listing: NormalizedEbayListing,
        alert_type: AlertType,
        score: Decimal,
        explanation: str,
        result: NotificationResult,
        error_message: str | None = None,
    ) -> AlertSentRecord:
        now = self._now()
        record = AlertSentRecord(
            id=uuid4(),
            user_id=watchlist.user_id,
            watchlist_id=watchlist.id,
            listing_seen_id=listing_seen.id,
            ebay_item_id=listing.ebay_item_id,
            alert_type=alert_type,
            price_at_alert=listing.current_bid or listing.price,
            currency=listing.current_bid_currency or listing.currency,
            score=score,
            explanation=explanation,
            telegram_message_id=result.telegram_message_id,
            delivery_status=result.status,
            error_message=error_message or result.reason,
            sent_at=now,
            created_at=now,
        )
        with self._lock:
            self._alerts.append(record)
        return record

    def clear(self) -> None:
        with self._lock:
            self._seen.clear()
            self._alerts.clear()

    @staticmethod
    def _now() -> datetime:
        return datetime.now(UTC)


listing_state_store = ListingStateStore()
