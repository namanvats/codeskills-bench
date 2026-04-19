"""Report window computation."""

from datetime import datetime, timedelta
from typing import Tuple


def current_report_window() -> Tuple[datetime, datetime]:
    """Return ``(window_start, window_end)`` around now in UTC, naive."""
    now = datetime.utcnow()
    return (now - timedelta(hours=1), now)
