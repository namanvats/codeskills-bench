"""TTL-based in-memory cache for user records."""

import time
from typing import Any, Dict, Optional


class TtlCache:
    """A small TTL-bounded dict-like cache."""

    def __init__(self, ttl_seconds: float = 60.0) -> None:
        self._ttl = ttl_seconds
        self._store: Dict[Any, tuple] = {}

    def get(self, key) -> Optional[Any]:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    def put(self, key, value) -> None:
        self._store[key] = (value, time.monotonic() + self._ttl)

    def invalidate(self, key) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()

    def size(self) -> int:
        return len(self._store)

    def contains(self, key) -> bool:
        return self.get(key) is not None
