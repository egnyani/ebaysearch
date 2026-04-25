from __future__ import annotations

from datetime import UTC, datetime
import logging
from threading import Event, Lock, Thread

from app.core.config import Settings, get_settings
from app.schemas.scheduler import SchedulerRunResult, SchedulerState
from app.services.ebay_client import EbayBrowseClient
from app.services.watchlist_processor import WatchlistProcessor


logger = logging.getLogger(__name__)


class LocalScheduler:
    """Single-process interval runner for local MVP watchlist checks."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._stop_event = Event()
        self._lock = Lock()
        self._thread: Thread | None = None
        self._last_run_started_at: datetime | None = None
        self._last_run_finished_at: datetime | None = None
        self._last_run: SchedulerRunResult | None = None

    def run_once(self) -> SchedulerRunResult:
        self._last_run_started_at = datetime.now(UTC)
        result = WatchlistProcessor(ebay_client=EbayBrowseClient()).run_once()
        self._last_run = result
        self._last_run_finished_at = result.finished_at
        return result

    def start(self) -> SchedulerState:
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return self.state()
            self._stop_event.clear()
            self._thread = Thread(target=self._run_loop, name="dealradar-scheduler", daemon=True)
            self._thread.start()
            return self.state()

    def stop(self) -> SchedulerState:
        with self._lock:
            self._stop_event.set()
            thread = self._thread
        if thread is not None:
            thread.join(timeout=2)
        return self.state()

    def state(self) -> SchedulerState:
        thread = self._thread
        return SchedulerState(
            running=thread is not None and thread.is_alive(),
            interval_minutes=self.settings.scheduler_interval_minutes,
            last_run_started_at=self._last_run_started_at,
            last_run_finished_at=self._last_run_finished_at,
            last_run=self._last_run,
        )

    def _run_loop(self) -> None:
        interval_seconds = self.settings.scheduler_interval_minutes * 60
        logger.info(
            "DealRadar scheduler started with interval_minutes=%s",
            self.settings.scheduler_interval_minutes,
        )
        while not self._stop_event.is_set():
            try:
                self.run_once()
            except Exception as exc:
                logger.warning("Scheduler cycle failed: %s", exc.__class__.__name__)
            if self._stop_event.wait(interval_seconds):
                break
        logger.info("DealRadar scheduler stopped")


local_scheduler = LocalScheduler()
