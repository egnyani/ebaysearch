from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID as PyUUID

from sqlalchemy import (
    Boolean,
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
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.alert_sent import AlertSent
    from app.models.listing_seen import ListingSeen
    from app.models.user import User


class Watchlist(Base):
    """Saved eBay monitoring rule with MVP seller trust filters."""

    __tablename__ = "watchlist"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="watchlist_name_not_blank"),
        CheckConstraint(
            "length(trim(raw_query)) > 0",
            name="watchlist_raw_query_not_blank",
        ),
        CheckConstraint(
            "length(trim(search_query)) > 0",
            name="watchlist_search_query_not_blank",
        ),
        CheckConstraint("max_price > 0", name="watchlist_max_price_positive"),
        CheckConstraint("currency = upper(currency)", name="watchlist_currency_uppercase"),
        CheckConstraint(
            "desired_condition is null or desired_condition in "
            "('new', 'open_box', 'certified_refurbished', "
            "'seller_refurbished', 'used', 'parts_only')",
            name="watchlist_condition_known",
        ),
        CheckConstraint(
            "min_seller_feedback_percent >= 0 and min_seller_feedback_percent <= 100",
            name="watchlist_feedback_percent_range",
        ),
        CheckConstraint(
            "min_seller_feedback_count >= 0",
            name="watchlist_feedback_count_non_negative",
        ),
        UniqueConstraint("user_id", "name", name="watchlist_user_name_unique"),
        Index("watchlist_user_active_idx", "user_id", "is_active"),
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
    name: Mapped[str] = mapped_column(Text, nullable=False)
    raw_query: Mapped[str] = mapped_column(Text, nullable=False)
    search_query: Mapped[str] = mapped_column(Text, nullable=False)
    max_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="USD",
        server_default=text("'USD'"),
    )
    desired_condition: Mapped[str | None] = mapped_column(Text)
    min_seller_feedback_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("98.00"),
        server_default=text("98.00"),
    )
    min_seller_feedback_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=100,
        server_default=text("100"),
    )
    parsed_filters: Mapped[dict | None] = mapped_column(JSONB)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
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

    user: Mapped[User] = relationship(back_populates="watchlist_items")
    listings_seen: Mapped[list[ListingSeen]] = relationship(
        back_populates="watchlist",
        passive_deletes=True,
    )
    alerts_sent: Mapped[list[AlertSent]] = relationship(
        back_populates="watchlist",
        passive_deletes=True,
    )
