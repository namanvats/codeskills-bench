"""Built-in profile definitions seeded at import time.

These are the profiles the application ships with. Runtime changes made
through :func:`app.profiles.update_profile` are stored elsewhere so
that the built-in definitions here are never mutated by runtime code.
"""


DEFAULT_PROFILES: dict = {
    "admin": {
        "role": "admin",
        "display_name": "Administrator",
        "permissions": ["read", "write", "delete", "manage_users"],
        "limits": {"rpm": 120, "daily_calls": 10000},
    },
    "editor": {
        "role": "editor",
        "display_name": "Editor",
        "permissions": ["read", "write"],
        "limits": {"rpm": 60, "daily_calls": 5000},
    },
    "viewer": {
        "role": "viewer",
        "display_name": "Viewer",
        "permissions": ["read"],
        "limits": {"rpm": 30, "daily_calls": 1000},
    },
    "service": {
        "role": "service",
        "display_name": "Service Account",
        "permissions": ["read", "write"],
        "limits": {"rpm": 600, "daily_calls": 100000},
    },
}


def known_profile_names() -> list:
    """Return the list of seeded profile names in insertion order."""
    return list(DEFAULT_PROFILES.keys())
