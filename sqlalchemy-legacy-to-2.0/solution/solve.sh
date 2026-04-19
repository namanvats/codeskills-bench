#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/reports.py").write_text('''"""Reporting helpers that run raw SQL for aggregates (SQLAlchemy 2.0)."""

from typing import List, Tuple

from sqlalchemy import text
from sqlalchemy.engine import Engine


class ReportGenerator:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def total_users(self) -> int:
        with self._engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) AS c FROM users"))
            return int(result.scalar())

    def users_by_role(self) -> List[Tuple[str, int]]:
        with self._engine.connect() as conn:
            result = conn.execute(
                text("SELECT role, COUNT(*) AS c FROM users GROUP BY role ORDER BY role")
            )
            return [(row[0], int(row[1])) for row in result.fetchall()]

    def editor_names(self) -> List[str]:
        with self._engine.connect() as conn:
            result = conn.execute(
                text("SELECT name FROM users WHERE role = 'editor' ORDER BY name")
            )
            return [row[0] for row in result.fetchall()]

    def max_user_id(self) -> int:
        with self._engine.connect() as conn:
            result = conn.execute(text("SELECT MAX(id) FROM users"))
            return int(result.scalar() or 0)
''')
PY
