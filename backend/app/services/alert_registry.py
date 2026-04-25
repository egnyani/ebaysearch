from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from threading import Lock

from app.schemas.ebay import NormalizedEbayListing
from app.schemas.notification import AlertType


@dataclass(slots=True)
class AlertRecord:
    ebay_item_id: str
    amount_at_alert: Decimal
    alert_type: AlertType


class InMemoryAlertRegistry:
    """Temporary duplicate guard until alerts_sent is backed by the database."""

    def __init__(self) -> None:
        self._records: dict[str, AlertRecord] = {}
        self._lock = Lock()

    def next_alert_type(
        self,
        listing: NormalizedEbayListing,
        requested_alert_type: AlertType,
        dedupe_key: str | None = None,
    ) -> AlertType | None:
        amount = _effective_amount(listing)
        key = dedupe_key or listing.ebay_item_id
        with self._lock:
            previous = self._records.get(key)
            if previous is None:
                return requested_alert_type
            if amount < previous.amount_at_alert:
                return "better_price"
            return None

    def record_sent(
        self,
        listing: NormalizedEbayListing,
        alert_type: AlertType,
        dedupe_key: str | None = None,
    ) -> None:
        key = dedupe_key or listing.ebay_item_id
        with self._lock:
            self._records[key] = AlertRecord(
                ebay_item_id=listing.ebay_item_id,
                amount_at_alert=_effective_amount(listing),
                alert_type=alert_type,
            )

    def clear(self) -> None:
        with self._lock:
            self._records.clear()


def _effective_amount(listing: NormalizedEbayListing) -> Decimal:
    amount = listing.current_bid or listing.price
    return Decimal(str(amount))


alert_registry = InMemoryAlertRegistry()
