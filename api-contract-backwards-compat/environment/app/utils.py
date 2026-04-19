"""Miscellaneous helpers used by the endpoint layer."""


def shallow_copy(payload: dict) -> dict:
    """Return a shallow copy of ``payload`` so downstream mutations are safe."""
    return dict(payload)


def audit_tag_for(payload: dict) -> str:
    """Produce a human-readable tag summarising a payload's shape."""
    keys = sorted(payload.keys())
    if "uid" in keys and "display_name" in keys:
        return "new-shape"
    if "id" in keys and "name" in keys:
        return "old-shape"
    return "unknown-shape"
