#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/scheduler.py").write_text('''"""Daily-09:00 scheduler (DST-aware)."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app.zones import require_supported


def next_9am_utc(zone_name: str, now_utc: datetime) -> datetime:
    """Return the next 09:00 local time (in the zone ``zone_name``) as UTC."""
    require_supported(zone_name)
    if now_utc.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware")
    now_utc = now_utc.astimezone(timezone.utc)

    tz = ZoneInfo(zone_name)
    now_local = now_utc.astimezone(tz)

    target_local = now_local.replace(hour=9, minute=0, second=0, microsecond=0)
    if now_local >= target_local:
        next_date = (now_local + timedelta(days=1)).date()
        target_local = datetime(
            next_date.year,
            next_date.month,
            next_date.day,
            9,
            0,
            tzinfo=tz,
        )

    return target_local.astimezone(timezone.utc)
''')
PY
