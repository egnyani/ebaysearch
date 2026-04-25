from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class WatchlistProcessResult(BaseModel):
    watchlist_id: UUID
    watchlist_name: str
    searched: bool
    parsed_filters_generated: bool = False
    listings_found: int = 0
    listings_seen: int = 0
    alerts_sent: int = 0
    alerts_skipped: int = 0
    alerts_failed: int = 0
    error: str | None = None


class SchedulerRunResult(BaseModel):
    started_at: datetime
    finished_at: datetime
    active_watchlists: int
    processed: int
    failed: int
    alerts_sent: int
    alerts_skipped: int
    alerts_failed: int = 0
    results: list[WatchlistProcessResult]


class SchedulerState(BaseModel):
    running: bool
    interval_minutes: int
    last_run_started_at: datetime | None = None
    last_run_finished_at: datetime | None = None
    last_run: SchedulerRunResult | None = None
