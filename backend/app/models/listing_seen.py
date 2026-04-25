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
    Integer,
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
    from app.models.alert_sent import AlertSent
    from app.models.user import User
    from app.models.watchlist import Watchlist


class ListingSeen(Base):
    """Observed eBay listing state used for matching and alert decisions."""

    __tablename__ = "listings_seen"
    __table_args__ = (
        CheckConstraint(
            "length(trim(ebay_item_id)) > 0",
            name="listings_seen_item_not_blank",
        ),
        CheckConstraint(
            "length(trim(title)) > 0",
            name="listings_seen_title_not_blank",
        ),
        CheckConstraint(
            "length(trim(listing_url)) > 0",
            name="listings_seen_url_not_blank",
        ),
        CheckConstraint("price >= 0", name="listings_seen_price_non_negative"),
        CheckConstraint(
            "currency = upper(currency)",
            name="listings_seen_currency_uppercase",
        ),
        CheckConstraint(
            "seller_feedback_percent >= 0 and seller_feedback_percent <= 100",
            name="listings_seen_feedback_percent_range",
        ),
        CheckConstraint(
            "seller_feedback_count >= 0",
            name="listings_seen_feedback_count_non_negative",
        ),
        CheckConstraint(
            "listing_status in ('active', 'ended', 'unavailable', 'unknown')",
            name="listings_seen_status_known",
        ),
        UniqueConstraint(
            "watchlist_id",
            "ebay_item_id",
            name="listings_seen_watchlist_item_unique",
        ),
        Index("listings_seen_user_idx", "user_id"),
        Index("listings_seen_ebay_item_idx", "ebay_item_id"),
        Index("listings_seen_watchlist_last_seen_idx", "watchlist_id", "last_seen_at"),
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
    ebay_item_id: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    listing_url: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="USD",
        server_default=text("'USD'"),
    )
    condition: Mapped[str | None] = mapped_column(Text)
    seller_username: Mapped[str] = mapped_column(Text, nullable=False)
    seller_feedback_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    seller_feedback_count: Mapped[int] = mapped_column(Integer, nullable=False)
    listing_status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    last_price_change_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user: Mapped[User] = relationship(back_populates="listings_seen")
    watchlist: Mapped[Watchlist] = relationship(back_populates="listings_seen")
    alerts_sent: Mapped[list[AlertSent]] = relationship(
        back_populates="listing_seen",
        passive_deletes=True,
    )
