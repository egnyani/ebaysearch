from __future__ import annotations

from decimal import Decimal
from html import escape
import logging
from typing import Any

import httpx

from app.core.config import Settings, get_settings
from app.schemas.ebay import NormalizedEbayListing
from app.schemas.notification import AlertType, DealAlertPayload, NotificationResult
from app.services.alert_registry import InMemoryAlertRegistry, alert_registry


logger = logging.getLogger(__name__)


class TelegramNotificationError(RuntimeError):
    """Base error for Telegram notification failures."""


class TelegramCredentialsMissingError(TelegramNotificationError):
    """Raised when Telegram bot token or chat id is not configured."""


class TelegramApiError(TelegramNotificationError):
    """Raised when Telegram returns an API error or malformed response."""


class TelegramNotificationService:
    """Sends formatted deal alerts through Telegram Bot API."""

    def __init__(
        self,
        settings: Settings | None = None,
        http_client: httpx.Client | None = None,
        registry: InMemoryAlertRegistry | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.http_client = http_client or httpx.Client(
            timeout=self.settings.telegram_request_timeout_seconds,
        )
        self.registry = registry or alert_registry

    def send_deal_alert(self, payload: DealAlertPayload) -> NotificationResult:
        alert_type = self.registry.next_alert_type(
            payload.listing,
            payload.alert_type,
            payload.dedupe_key,
        )
        if alert_type is None:
            return NotificationResult(
                status="skipped",
                alert_type=payload.alert_type,
                reason="duplicate listing alert suppressed",
            )

        message = format_deal_message(payload.listing, payload.explanation, alert_type)
        telegram_message_id = self._send_message(message)
        self.registry.record_sent(payload.listing, alert_type, payload.dedupe_key)
        return NotificationResult(
            status="sent",
            alert_type=alert_type,
            telegram_message_id=telegram_message_id,
        )

    def _send_message(self, message: str) -> str | None:
        if not self.settings.telegram_bot_token or not self.settings.telegram_chat_id:
            raise TelegramCredentialsMissingError("Telegram credentials are not configured")

        try:
            response = self.http_client.post(
                f"https://api.telegram.org/bot{self.settings.telegram_bot_token}/sendMessage",
                json={
                    "chat_id": self.settings.telegram_chat_id,
                    "text": message,
                    "parse_mode": "HTML",
                    "link_preview_options": {"is_disabled": True},
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning("Telegram sendMessage returned status %s", exc.response.status_code)
            raise TelegramApiError("Telegram sendMessage request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning("Telegram sendMessage failed: %s", exc.__class__.__name__)
            raise TelegramApiError("Telegram sendMessage request failed") from exc
        except ValueError as exc:
            raise TelegramApiError("Telegram sendMessage returned invalid JSON") from exc

        if not isinstance(payload, dict) or payload.get("ok") is not True:
            raise TelegramApiError("Telegram sendMessage was not accepted")

        result = payload.get("result")
        if isinstance(result, dict) and result.get("message_id") is not None:
            return str(result["message_id"])
        return None


def format_deal_message(
    listing: NormalizedEbayListing,
    explanation: str,
    alert_type: AlertType = "new_listing",
) -> str:
    buying_type = _buying_type(listing)
    lines = [
        f"<b>{escape(listing.title)}</b>",
        "",
        f"<b>Price</b>: {escape(_money(listing.price, listing.currency))}",
        f"<b>Seller</b>: {escape(str(listing.seller_feedback_percent))}% positive ({listing.seller_feedback_count} feedback)",
        f"<b>Shipping</b>: {escape(_money_or_unknown(listing.shipping_cost, listing.shipping_currency))}",
        f"<b>Import fees</b>: {_import_fee_status(listing)}",
        f"<b>Buying type</b>: {escape(buying_type)}",
    ]

    if "AUCTION" in listing.buying_options:
        if listing.current_bid is not None:
            lines.append(
                f"<b>Current bid</b>: {escape(_money(listing.current_bid, listing.current_bid_currency or listing.currency))}"
            )
        if listing.bid_count is not None:
            lines.append(f"<b>Bid count</b>: {listing.bid_count}")

    lines.extend(
        [
            "",
            f"<b>Reason</b>: {escape(explanation)}",
            f"<b>Alert</b>: {escape(_alert_label(alert_type))}",
            "",
            f"<a href=\"{escape(listing.listing_url, quote=True)}\">Open listing</a>",
        ]
    )
    return "\n".join(lines)


def _alert_label(alert_type: AlertType) -> str:
    return {
        "new_listing": "DealRadar Alert",
        "better_price": "DealRadar Better Price",
        "stronger_listing": "DealRadar Stronger Listing",
        "reappeared": "DealRadar Listing Reappeared",
    }[alert_type]


def _buying_type(listing: NormalizedEbayListing) -> str:
    if not listing.buying_options:
        return "Unknown"
    labels = {
        "FIXED_PRICE": "Fixed price",
        "AUCTION": "Auction",
        "BEST_OFFER": "Best offer",
    }
    return ", ".join(labels.get(option, option.title()) for option in listing.buying_options)


def _money(amount: Decimal, currency: str) -> str:
    normalized_amount = Decimal(str(amount))
    return f"{currency} {normalized_amount:.2f}"


def _money_or_unknown(amount: Decimal | None, currency: str | None) -> str:
    if amount is None or currency is None:
        return "Unknown"
    return _money(amount, currency)


def _import_fee_status(listing: NormalizedEbayListing) -> str:
    if not listing.has_import_charges:
        return "None"
    if listing.import_charges is None or listing.import_charges_currency is None:
        return "Yes"
    return f"Yes, {escape(_money(listing.import_charges, listing.import_charges_currency))}"
