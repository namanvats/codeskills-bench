#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/report.py").write_text('''"""Order-report generator."""

from typing import List

from app.models import ReportRow
from app.repository import OrderRepository


class OrderReport:
    """Stateless helper around a repository."""

    def __init__(self, repo: OrderRepository) -> None:
        self._repo = repo

    def generate(self, order_ids: List[int]) -> List[ReportRow]:
        """Return one :class:`ReportRow` per order id, in input order."""
        if not order_ids:
            return []

        # Deduplicate to request each id only once, but keep the input
        # order so the returned rows match the caller\'s sequence.
        unique_order_ids = list(dict.fromkeys(order_ids))
        orders = self._repo.get_orders(unique_order_ids)

        user_ids = list(dict.fromkeys(orders[oid].user_id for oid in unique_order_ids))
        users = self._repo.get_users(user_ids)

        address_ids = list(dict.fromkeys(users[uid].address_id for uid in user_ids))
        addresses = self._repo.get_addresses(address_ids)

        rows: List[ReportRow] = []
        for oid in order_ids:
            order = orders[oid]
            user = users[order.user_id]
            address = addresses[user.address_id]
            rows.append(
                ReportRow(
                    order_id=order.id,
                    user_name=user.name,
                    city=address.city,
                    total_cents=order.total_cents,
                )
            )
        return rows
''')
PY
