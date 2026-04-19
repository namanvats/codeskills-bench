"""Integration entry point."""

from datetime import datetime, timezone

from app.scheduler import next_9am_utc


def describe_next_run(zone_name: str) -> str:
    return next_9am_utc(zone_name, datetime.now(timezone.utc)).isoformat()
