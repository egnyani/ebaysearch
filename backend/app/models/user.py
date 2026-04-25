from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID as PyUUID

from sqlalchemy import CheckConstraint, DateTime, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.alert_sent import AlertSent
    from app.models.listing_seen import ListingSeen
    from app.models.watchlist import Watchlist


class User(Base):
    """MVP user record with contact fields, not full authentication."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "email is not null or telegram_chat_id is not null",
            name="users_contact_required",
        ),
    )

    id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    telegram_chat_id: Mapped[str | None] = mapped_column(Text, unique=True)
    display_name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="Default User",
        server_default=text("'Default User'"),
    )
    timezone: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="America/New_York",
        server_default=text("'America/New_York'"),
    )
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

    watchlist_items: Mapped[list[Watchlist]] = relationship(
        back_populates="user",
        passive_deletes=True,
    )
    listings_seen: Mapped[list[ListingSeen]] = relationship(
        back_populates="user",
        passive_deletes=True,
    )
    alerts_sent: Mapped[list[AlertSent]] = relationship(
        back_populates="user",
        passive_deletes=True,
    )
