"""Known timezone identifiers for the scheduler.

The identifiers here are IANA names. Lookups should go through
``zoneinfo.ZoneInfo`` — this module only provides the whitelist of
zones the scheduler is willing to accept.
"""

from app.errors import UnknownTimezone


SUPPORTED_ZONES = frozenset(
    {
        "UTC",
        "Europe/London",
        "Europe/Berlin",
        "America/New_York",
        "Asia/Tokyo",
        "Asia/Kolkata",
    }
)


def require_supported(zone_name: str) -> str:
    if zone_name not in SUPPORTED_ZONES:
        raise UnknownTimezone(f"unknown timezone: {zone_name!r}")
    return zone_name
