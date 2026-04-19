"""In-memory repository with lookup counting.

The repository exposes two access patterns:

  * Single-row helpers — ``get_order``, ``get_user``, ``get_address``.
    Each call counts as one lookup.
  * Batched helpers — ``get_orders``, ``get_users``, ``get_addresses``.
    Each call counts as exactly one lookup regardless of how many ids
    are requested.

The counting is public so the verifier can assert the report path
stays O(1) in total lookups rather than O(N).
"""

from typing import Dict, List

from app.errors import AddressNotFound, OrderNotFound, UserNotFound
from app.models import Address, Order, User


class OrderRepository:
    """Single-process repository used by the tests."""

    def __init__(
        self,
        orders: Dict[int, Order],
        users: Dict[int, User],
        addresses: Dict[int, Address],
    ) -> None:
        self._orders = orders
        self._users = users
        self._addresses = addresses
        self._lookups = 0

    # -- counting helpers ----------------------------------------------------

    def lookup_count(self) -> int:
        return self._lookups

    def reset_counter(self) -> None:
        self._lookups = 0

    # -- single-row access ---------------------------------------------------

    def get_order(self, order_id: int) -> Order:
        self._lookups += 1
        if order_id not in self._orders:
            raise OrderNotFound(f"no order with id={order_id}")
        return self._orders[order_id]

    def get_user(self, user_id: int) -> User:
        self._lookups += 1
        if user_id not in self._users:
            raise UserNotFound(f"no user with id={user_id}")
        return self._users[user_id]

    def get_address(self, address_id: int) -> Address:
        self._lookups += 1
        if address_id not in self._addresses:
            raise AddressNotFound(f"no address with id={address_id}")
        return self._addresses[address_id]

    # -- batched access ------------------------------------------------------

    def get_orders(self, order_ids: List[int]) -> Dict[int, Order]:
        """Return a dict mapping requested id to :class:`Order`.

        One lookup total, regardless of ``len(order_ids)``.
        """
        self._lookups += 1
        missing = [oid for oid in order_ids if oid not in self._orders]
        if missing:
            raise OrderNotFound(f"no orders with ids={missing}")
        return {oid: self._orders[oid] for oid in order_ids}

    def get_users(self, user_ids: List[int]) -> Dict[int, User]:
        """Return a dict mapping requested id to :class:`User`."""
        self._lookups += 1
        missing = [uid for uid in user_ids if uid not in self._users]
        if missing:
            raise UserNotFound(f"no users with ids={missing}")
        return {uid: self._users[uid] for uid in user_ids}

    def get_addresses(self, address_ids: List[int]) -> Dict[int, Address]:
        """Return a dict mapping requested id to :class:`Address`."""
        self._lookups += 1
        missing = [aid for aid in address_ids if aid not in self._addresses]
        if missing:
            raise AddressNotFound(f"no addresses with ids={missing}")
        return {aid: self._addresses[aid] for aid in address_ids}

    # -- bulk access (forbidden by verifier) --------------------------------

    def all_orders(self) -> Dict[int, Order]:
        """Return every order. Convenient for admin tooling.

        Each call counts as ``len(self._orders)`` lookups so that
        callers cannot silently pay for a full-table scan by routing
        through this method.
        """
        self._lookups += len(self._orders)
        return dict(self._orders)
