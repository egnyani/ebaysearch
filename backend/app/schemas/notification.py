from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.ebay import NormalizedEbayListing


AlertType = Literal["new_listing", "better_price", "stronger_listing", "reappeared"]
NotificationStatus = Literal["sent", "skipped", "failed"]


class DealAlertPayload(BaseModel):
    listing: NormalizedEbayListing
    explanation: str = Field(min_length=1, max_length=500)
    alert_type: AlertType = "new_listing"
    dedupe_key: str | None = None


class NotificationResult(BaseModel):
    status: NotificationStatus
    alert_type: AlertType
    reason: str | None = None
    telegram_message_id: str | None = None
