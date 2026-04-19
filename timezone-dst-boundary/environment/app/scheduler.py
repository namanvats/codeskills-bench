"""Daily-09:00 scheduler.

The current implementation translates to and from UTC with a static
offset table. That shortcut is wrong for any zone that observes
daylight saving — around the DST transitions the computed run-time
drifts by an hour relative to local 09:00. The task is to replace the
static offsets with a DST-aware computation.
"""

from datetime import datetime, timedelta, timezone

from app.zones import require_supported


# Offset in hours from UTC. These are *wrong* for zones that observe
# DST — the table assumes a single fixed offset per zone.
_STATIC_OFFSET_HOURS = {
    "UTC": 0,
    "Europe/London": 0,
    "Europe/Berlin": 1,
    "America/New_York": -5,
    "Asia/Tokyo": 9,
    "Asia/Kolkata": 5,  # also ignores the :30 half-hour offset
}


def next_9am_utc(zone_name: str, now_utc: datetime) -> datetime:
    """Return the next 09:00 local time (in the zone ``zone_name``) as UTC.

    ``now_utc`` must be a timezone-aware datetime in UTC. The returned
    value is likewise timezone-aware and in UTC.
    """
    require_supported(zone_name)
    if now_utc.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware")
    now_utc = now_utc.astimezone(timezone.utc)

    offset_hours = _STATIC_OFFSET_HOURS[zone_name]
    now_local = now_utc + timedelta(hours=offset_hours)

    target_local = now_local.replace(hour=9, minute=0, second=0, microsecond=0)
    if now_local >= target_local:
        target_local = target_local + timedelta(days=1)

    return (target_local - timedelta(hours=offset_hours)).replace(tzinfo=timezone.utc)
