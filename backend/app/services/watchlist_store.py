from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from threading import Lock
from typing import Any
from uuid import UUID, uuid4

from app.schemas.llm_parser import ParsedWatchlistFilters
from app.schemas.watchlist import WatchlistCreate, WatchlistUpdate


@dataclass(slots=True)
class WatchlistRecord:
    """In-memory record shaped like the watchlist database model."""

    id: UUID
    user_id: UUID
    name: str
    raw_query: str
    search_query: str
    max_price: Decimal
    currency: str
    desired_condition: str | None
    min_seller_feedback_percent: Decimal
    min_seller_feedback_count: int
    parsed_filters: dict[str, Any] | None
    is_active: bool
    last_checked_at: datetime | None
    created_at: datetime
    updated_at: datetime


class WatchlistConflictError(ValueError):
    """Raised when a user tries to reuse a watchlist name."""


class WatchlistStore:
    """Temporary watchlist storage until a real database session is configured."""

    def __init__(self) -> None:
        self._records: dict[UUID, WatchlistRecord] = {}
        self._lock = Lock()

    def create(self, user_id: UUID, payload: WatchlistCreate) -> WatchlistRecord:
        with self._lock:
            self._ensure_name_available(user_id, payload.name)
            now = self._now()
            record = WatchlistRecord(
                id=uuid4(),
                user_id=user_id,
                name=payload.name,
                raw_query=payload.raw_query,
                search_query=payload.search_query,
                max_price=payload.max_price,
                currency=payload.currency,
                desired_condition=payload.desired_condition,
                min_seller_feedback_percent=payload.min_seller_feedback_percent,
                min_seller_feedback_count=payload.min_seller_feedback_count,
                parsed_filters=None,
                is_active=payload.is_active,
                last_checked_at=None,
                created_at=now,
                updated_at=now,
            )
            self._records[record.id] = record
            return record

    def list(self, user_id: UUID, is_active: bool | None = None) -> list[WatchlistRecord]:
        with self._lock:
            records = [
                record
                for record in self._records.values()
                if record.user_id == user_id
                and (is_active is None or record.is_active == is_active)
            ]
            return sorted(records, key=lambda record: record.created_at)

    def get(self, user_id: UUID, watchlist_id: UUID) -> WatchlistRecord | None:
        with self._lock:
            record = self._records.get(watchlist_id)
            if record is None or record.user_id != user_id:
                return None
            return record

    def update(
        self,
        user_id: UUID,
        watchlist_id: UUID,
        payload: WatchlistUpdate,
    ) -> WatchlistRecord | None:
        with self._lock:
            record = self._records.get(watchlist_id)
            if record is None or record.user_id != user_id:
                return None

            updates = payload.model_dump(exclude_unset=True)
            requested_name = updates.get("name")
            if requested_name is not None and requested_name != record.name:
                self._ensure_name_available(user_id, requested_name, exclude_id=watchlist_id)

            for field, value in updates.items():
                setattr(record, field, value)
            if {"raw_query", "search_query", "max_price", "desired_condition"}.intersection(
                updates
            ):
                record.parsed_filters = None
            record.updated_at = self._now()
            return record

    def set_parsed_filters(
        self,
        user_id: UUID,
        watchlist_id: UUID,
        filters: ParsedWatchlistFilters,
    ) -> WatchlistRecord | None:
        with self._lock:
            record = self._records.get(watchlist_id)
            if record is None or record.user_id != user_id:
                return None
            record.parsed_filters = filters.model_dump(mode="json")
            record.updated_at = self._now()
            return record

    def set_active(
        self,
        user_id: UUID,
        watchlist_id: UUID,
        is_active: bool,
    ) -> WatchlistRecord | None:
        with self._lock:
            record = self._records.get(watchlist_id)
            if record is None or record.user_id != user_id:
                return None
            record.is_active = is_active
            record.updated_at = self._now()
            return record

    def delete(self, user_id: UUID, watchlist_id: UUID) -> bool:
        with self._lock:
            record = self._records.get(watchlist_id)
            if record is None or record.user_id != user_id:
                return False
            del self._records[watchlist_id]
            return True

    def clear(self) -> None:
        with self._lock:
            self._records.clear()

    def _ensure_name_available(
        self,
        user_id: UUID,
        name: str,
        exclude_id: UUID | None = None,
    ) -> None:
        for record in self._records.values():
            if (
                record.user_id == user_id
                and record.name == name
                and record.id != exclude_id
            ):
                raise WatchlistConflictError("watchlist name already exists for this user")

    @staticmethod
    def _now() -> datetime:
        return datetime.now(UTC)


watchlist_store = WatchlistStore()
