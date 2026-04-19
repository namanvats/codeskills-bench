"""Shape validators for profile dicts.

These functions do not mutate anything and do not hold state between
calls. They are pure predicates used by test fixtures and by external
callers who want to sanity-check a profile dict before passing it to
the permission layer.
"""


_REQUIRED_KEYS = frozenset({"role", "display_name", "permissions", "limits"})


def is_well_formed(profile: dict) -> bool:
    """Return ``True`` if ``profile`` has the expected top-level keys."""
    if not isinstance(profile, dict):
        return False
    return _REQUIRED_KEYS.issubset(profile.keys())


def has_expected_limit_keys(profile: dict) -> bool:
    limits = profile.get("limits")
    if not isinstance(limits, dict):
        return False
    return "rpm" in limits and "daily_calls" in limits


def assert_well_formed(profile: dict) -> None:
    if not is_well_formed(profile):
        raise ValueError("profile missing required keys")
    if not has_expected_limit_keys(profile):
        raise ValueError("profile limits missing rpm or daily_calls")
