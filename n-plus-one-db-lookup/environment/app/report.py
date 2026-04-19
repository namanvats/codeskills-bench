"""Order-report generator.

Given a list of order ids, produces a flat list of :class:`ReportRow`
objects joining orders, users, and addresses.

The current implementation makes one lookup per row per entity, which
is fine at small N but pages hard at production volume. The task is to
replace the inner loop with a batched access pattern that keeps the
total number of lookups bounded by a small constant.
"""

from typing import List

from app.models import ReportRow
from app.repository import OrderRepository


class OrderReport:
    """Stateless helper around a repository."""

    def __init__(self, repo: OrderRepository) -> None:
        self._repo = repo

    def generate(self, order_ids: List[int]) -> List[ReportRow]:
        """Return one :class:`ReportRow` per order id, in input order."""
        rows: List[ReportRow] = []
        for oid in order_ids:
            order = self._repo.get_order(oid)
            user = self._repo.get_user(order.user_id)
            address = self._repo.get_address(user.address_id)
            rows.append(
                ReportRow(
                    order_id=order.id,
                    user_name=user.name,
                    city=address.city,
                    total_cents=order.total_cents,
                )
            )
        return rows
