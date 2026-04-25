"""Import models so SQLAlchemy metadata can discover every table."""

from app.models.alert_sent import AlertSent
from app.models.listing_seen import ListingSeen
from app.models.user import User
from app.models.watchlist import Watchlist

__all__ = ["AlertSent", "ListingSeen", "User", "Watchlist"]
