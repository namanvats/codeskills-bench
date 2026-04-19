"""Permission resolution on top of loaded profiles.

These helpers read a profile dict and answer authorization questions.
They never mutate the profile they receive — if you need to evaluate
an elevated role for a single check, use :func:`with_elevated_role`,
which returns a new dict, or mutate a local copy you own.
"""

from typing import Iterable


def has_permission(profile: dict, action: str) -> bool:
    """Return ``True`` if ``profile`` grants ``action``."""
    return action in profile.get("permissions", [])


def has_any_permission(profile: dict, actions: Iterable[str]) -> bool:
    perms = set(profile.get("permissions", []))
    return any(action in perms for action in actions)


def has_all_permissions(profile: dict, actions: Iterable[str]) -> bool:
    perms = set(profile.get("permissions", []))
    return all(action in perms for action in actions)


def with_elevated_role(profile: dict, role: str) -> dict:
    """Return a *new* profile dict with ``role`` substituted.

    Existing callers that legitimately need a one-shot role elevation
    use this instead of mutating the profile they were handed.
    """
    elevated = dict(profile)
    elevated["role"] = role
    return elevated


def summarize_limits(profile: dict) -> str:
    limits = profile.get("limits", {})
    rpm = limits.get("rpm", 0)
    daily = limits.get("daily_calls", 0)
    return f"rpm={rpm}, daily={daily}"
