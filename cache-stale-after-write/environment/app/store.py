"""In-memory data store standing in for a database."""

from copy import deepcopy
from typing import Dict, Optional

from app.errors import UserNotFound


class UserStore:
    def __init__(self) -> None:
        self._rows: Dict[int, dict] = {
            1: {"id": 1, "name": "alice", "role": "admin"},
            2: {"id": 2, "name": "bob", "role": "editor"},
            3: {"id": 3, "name": "cat", "role": "viewer"},
        }

    def read(self, user_id: int) -> dict:
        if user_id not in self._rows:
            raise UserNotFound(f"no user with id={user_id}")
        return deepcopy(self._rows[user_id])

    def write(self, user_id: int, changes: dict) -> dict:
        if user_id not in self._rows:
            raise UserNotFound(f"no user with id={user_id}")
        self._rows[user_id].update(changes)
        return deepcopy(self._rows[user_id])

    def delete(self, user_id: int) -> None:
        if user_id not in self._rows:
            raise UserNotFound(f"no user with id={user_id}")
        del self._rows[user_id]

    def create(self, row: dict) -> dict:
        if "id" not in row:
            raise ValueError("row requires an id")
        self._rows[row["id"]] = dict(row)
        return deepcopy(self._rows[row["id"]])
