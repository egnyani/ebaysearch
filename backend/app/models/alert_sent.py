from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as PyUUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.listing_seen import ListingSeen
    from app.models.user import User
    from app.models.watchlist import Watchlist


class AlertSent(Base):
    """Notification record used for alert history and deduplication."""

    __tablename__ = "alerts_sent"
    __table_args__ = (
        CheckConstraint(
            "alert_type in ('new_listing', 'better_price', 'stronger_listing', 'reappeared')",
            name="alerts_sent_type_known",
        ),
        CheckConstraint("price_at_alert >= 0", name="alerts_sent_price_non_negative"),
        CheckConstraint("currency = upper(currency)", name="alerts_sent_currency_uppercase"),
        CheckConstraint(
            "score is null or (score >= 0 and score <= 100)",
            name="alerts_sent_score_range",
        ),
        CheckConstraint(
            "delivery_status in ('sent', 'failed', 'skipped')",
            name="alerts_sent_delivery_status_known",
        ),
        UniqueConstraint(
            "watchlist_id",
            "listing_seen_id",
            "alert_type",
            "price_at_alert",
            name="alerts_sent_dedupe",
        ),
        Index("alerts_sent_user_sent_at_idx", "user_id", "sent_at"),
        Index("alerts_sent_listing_idx", "listing_seen_id"),
    )

    id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    watchlist_id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("watchlist.id", ondelete="CASCADE"),
        nullable=False,
    )
    listing_seen_id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("listings_seen.id", ondelete="CASCADE"),
        nullable=False,
    )
    alert_type: Mapped[str] = mapped_column(Text, nullable=False)
    price_at_alert: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="USD",
        server_default=text("'USD'"),
    )
    score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    explanation: Mapped[str | None] = mapped_column(Text)
    telegram_message_id: Mapped[str | None] = mapped_column(Text)
    delivery_status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="sent",
        server_default=text("'sent'"),
    )
    error_message: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    user: Mapped[User] = relationship(back_populates="alerts_sent")
    watchlist: Mapped[Watchlist] = relationship(back_populates="alerts_sent")
    listing_seen: Mapped[ListingSeen] = relationship(back_populates="alerts_sent")
