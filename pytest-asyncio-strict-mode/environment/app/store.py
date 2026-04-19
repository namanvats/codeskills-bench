"""In-memory data store used by the async service."""

_DATA = {
    "user-1": {"name": "alice", "role": "admin"},
    "user-2": {"name": "bob", "role": "editor"},
    "user-3": {"name": "cat", "role": "viewer"},
}


def fetch_record(key: str):
    return _DATA.get(key)
