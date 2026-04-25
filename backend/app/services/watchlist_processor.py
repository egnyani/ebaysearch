from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
import logging
from typing import Protocol

from app.core.config import Settings, get_settings
from app.schemas.ebay import NormalizedEbayListing
from app.schemas.llm_parser import ParsedWatchlistFilters, WatchlistParseResponse
from app.schemas.notification import DealAlertPayload, NotificationResult
from app.schemas.scheduler import SchedulerRunResult, WatchlistProcessResult
from app.services.ebay_client import EbayCredentialsMissingError, EbaySearchClient
from app.services.listing_scoring import score_listing
from app.services.listing_state_store import ListingStateStore, listing_state_store
from app.services.llm_parser import WatchlistQueryParser
from app.services.telegram_notifications import TelegramNotificationService
from app.services.watchlist_search_inputs import build_search_input_from_filters
from app.services.watchlist_store import WatchlistRecord, WatchlistStore, watchlist_store


logger = logging.getLogger(__name__)
MIN_ALERT_SCORE = Decimal("65")


class NotificationService(Protocol):
    def send_deal_alert(self, payload: DealAlertPayload):
        """Send or skip a deal alert for a processed listing."""


class QueryParser(Protocol):
    def parse(self, raw_query: str) -> WatchlistParseResponse:
        """Parse a watchlist query into validated search filters."""


class WatchlistProcessor:
    """Orchestrates active watchlist checks without owning eBay or Telegram logic."""

    def __init__(
        self,
        ebay_client: EbaySearchClient,
        notification_service: NotificationService | None = None,
        store: WatchlistStore | None = None,
        state_store: ListingStateStore | None = None,
        parser: QueryParser | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.ebay_client = ebay_client
        self.notification_service = notification_service or TelegramNotificationService()
        self.store = store or watchlist_store
        self.state_store = state_store or listing_state_store
        self.parser = parser or WatchlistQueryParser()
        self.settings = settings or get_settings()

    def run_once(self) -> SchedulerRunResult:
        started_at = datetime.now(UTC)
        active_watchlists = self.store.list(
            self.settings.default_user_id,
            is_active=True,
        )
        results: list[WatchlistProcessResult] = []

        for watchlist in active_watchlists:
            results.append(self._process_watchlist(watchlist))

        finished_at = datetime.now(UTC)
        return SchedulerRunResult(
            started_at=started_at,
            finished_at=finished_at,
            active_watchlists=len(active_watchlists),
            processed=sum(1 for result in results if result.searched),
            failed=sum(1 for result in results if result.error is not None),
            alerts_sent=sum(result.alerts_sent for result in results),
            alerts_skipped=sum(result.alerts_skipped for result in results),
            alerts_failed=sum(result.alerts_failed for result in results),
            results=results,
        )

    def _process_watchlist(self, watchlist: WatchlistRecord) -> WatchlistProcessResult:
        try:
            filters, generated_filters = self._ensure_parsed_filters(watchlist)
            search_input = build_search_input_from_filters(
                watchlist,
                filters,
                self.settings.scheduler_search_limit,
            )
            search_result = self.ebay_client.search(search_input)
            alerts_sent, alerts_skipped, alerts_failed = self._process_listings(
                watchlist,
                search_result.listings,
            )
            self._mark_checked(watchlist)
            return WatchlistProcessResult(
                watchlist_id=watchlist.id,
                watchlist_name=watchlist.name,
                searched=True,
                parsed_filters_generated=generated_filters,
                listings_found=len(search_result.listings),
                listings_seen=len(search_result.listings),
                alerts_sent=alerts_sent,
                alerts_skipped=alerts_skipped,
                alerts_failed=alerts_failed,
            )
        except Exception as exc:
            safe_message = _safe_processing_error(exc)
            error_detail = (
                f"{exc.__class__.__name__}: {safe_message}"
                if safe_message
                else exc.__class__.__name__
            )
            logger.warning(
                "Watchlist processing failed for watchlist_id=%s error=%s detail=%s",
                watchlist.id,
                exc.__class__.__name__,
                safe_message or exc.__class__.__name__,
            )
            return WatchlistProcessResult(
                watchlist_id=watchlist.id,
                watchlist_name=watchlist.name,
                searched=False,
                error=error_detail,
            )

    def _ensure_parsed_filters(
        self,
        watchlist: WatchlistRecord,
    ) -> tuple[ParsedWatchlistFilters, bool]:
        if watchlist.parsed_filters is not None:
            try:
                return ParsedWatchlistFilters.model_validate(watchlist.parsed_filters), False
            except Exception:
                logger.warning(
                    "Stored parsed filters were invalid; regenerating watchlist_id=%s",
                    watchlist.id,
                )

        parsed = self.parser.parse(watchlist.raw_query).filters
        self.store.set_parsed_filters(watchlist.user_id, watchlist.id, parsed)
        return parsed, True

    def _process_listings(
        self,
        watchlist: WatchlistRecord,
        listings: list[NormalizedEbayListing],
    ) -> tuple[int, int, int]:
        sent = 0
        skipped = 0
        failed = 0
        for listing in listings:
            listing_score = score_listing(watchlist, listing)
            seen_record, _is_new = self.state_store.upsert_seen(
                watchlist,
                listing,
                listing_score.score,
            )
            current_price = listing.current_bid or listing.price
            alert_type = self.state_store.next_alert_type(
                watchlist.id,
                listing.ebay_item_id,
                current_price,
                listing_score.score,
            )
            if alert_type is None or listing_score.score < MIN_ALERT_SCORE:
                skipped += 1
                continue

            explanation = self._explain_listing(watchlist, listing, listing_score.reason)
            try:
                result = self.notification_service.send_deal_alert(
                    DealAlertPayload(
                        listing=listing,
                        explanation=explanation,
                        alert_type=alert_type,
                        dedupe_key=f"{watchlist.id}:{listing.ebay_item_id}",
                    )
                )
                self.state_store.record_alert(
                    watchlist,
                    seen_record,
                    listing,
                    alert_type,
                    listing_score.score,
                    explanation,
                    result,
                )
                if result.status == "sent":
                    sent += 1
                elif result.status == "skipped":
                    skipped += 1
                else:
                    failed += 1
            except Exception as exc:
                failed += 1
                logger.warning(
                    "Alert delivery failed watchlist_id=%s ebay_item_id=%s error=%s",
                    watchlist.id,
                    listing.ebay_item_id,
                    exc.__class__.__name__,
                )
                self.state_store.record_alert(
                    watchlist,
                    seen_record,
                    listing,
                    alert_type,
                    listing_score.score,
                    explanation,
                    NotificationResult(
                        status="failed",
                        alert_type=alert_type,
                        reason=exc.__class__.__name__,
                    ),
                    error_message=exc.__class__.__name__,
                )
        return sent, skipped, failed

    def _mark_checked(self, watchlist: WatchlistRecord) -> None:
        watchlist.last_checked_at = datetime.now(UTC)
        watchlist.updated_at = watchlist.last_checked_at

    @staticmethod
    def _explain_listing(
        watchlist: WatchlistRecord,
        listing: NormalizedEbayListing,
        score_reason: str,
    ) -> str:
        return (
            f"Matches '{watchlist.name}' under {watchlist.currency} "
            f"{watchlist.max_price:.2f}: {score_reason}."
        )


def _safe_processing_error(exc: Exception) -> str:
    if isinstance(exc, EbayCredentialsMissingError):
        return str(exc)
    return ""
