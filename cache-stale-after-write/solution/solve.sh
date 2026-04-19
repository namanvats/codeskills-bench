#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/service.py").write_text('''"""User service with a read-through cache in front of the store."""

from app.cache import TtlCache
from app.store import UserStore


class UserService:
    def __init__(self, store: UserStore = None, ttl_seconds: float = 60.0) -> None:
        self._store = store or UserStore()
        self._cache = TtlCache(ttl_seconds=ttl_seconds)

    def get_profile(self, user_id: int) -> dict:
        cached = self._cache.get(user_id)
        if cached is not None:
            return cached
        row = self._store.read(user_id)
        self._cache.put(user_id, row)
        return row

    def update_profile(self, user_id: int, changes: dict) -> dict:
        result = self._store.write(user_id, changes)
        self._cache.invalidate(user_id)
        return result

    def delete_profile(self, user_id: int) -> None:
        self._store.delete(user_id)
        self._cache.invalidate(user_id)

    def create_profile(self, row: dict) -> dict:
        created = self._store.create(row)
        self._cache.put(created["id"], created)
        return created

    def cache_size(self) -> int:
        return self._cache.size()
''')
PY
