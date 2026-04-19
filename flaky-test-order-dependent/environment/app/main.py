"""Integration entry point used by the app's request handler."""

from app.audit import record_access
from app.permissions import has_permission
from app.profiles import load_profile


def get_effective_profile(user_id: str, profile_name: str) -> dict:
    """Look up the profile for ``profile_name`` and audit the access."""
    record_access(user_id, profile_name)
    return load_profile(profile_name)


def authorize(user_id: str, profile_name: str, action: str) -> bool:
    """Return ``True`` if ``user_id`` is authorized for ``action``."""
    profile = get_effective_profile(user_id, profile_name)
    return has_permission(profile, action)
