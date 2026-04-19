"""Reporting helpers that run raw SQL for aggregates.

These helpers were written against SQLAlchemy 1.4 where
``engine.execute(raw_sql_string)`` worked. SQLAlchemy 2.0 removed that
method from :class:`~sqlalchemy.engine.Engine` — the calls below now
raise ``AttributeError`` at runtime.
"""

from typing import List, Tuple

from sqlalchemy.engine import Engine


class ReportGenerator:
    """Runs raw-SQL aggregates against the application database."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def total_users(self) -> int:
        result = self._engine.execute("SELECT COUNT(*) AS c FROM users")
        return int(result.scalar())

    def users_by_role(self) -> List[Tuple[str, int]]:
        result = self._engine.execute(
            "SELECT role, COUNT(*) AS c FROM users GROUP BY role ORDER BY role"
        )
        return [(row[0], int(row[1])) for row in result.fetchall()]

    def editor_names(self) -> List[str]:
        result = self._engine.execute(
            "SELECT name FROM users WHERE role = 'editor' ORDER BY name"
        )
        return [row[0] for row in result.fetchall()]

    def max_user_id(self) -> int:
        result = self._engine.execute("SELECT MAX(id) FROM users")
        return int(result.scalar() or 0)
