"""Deterministic fixture factory used by tests and examples."""

from app.models import Address, Order, User
from app.repository import OrderRepository


def build_repository(n_orders: int = 50) -> OrderRepository:
    """Return a repository with ``n_orders`` rows joining users and addresses."""
    addresses = {
        i: Address(id=i, line1=f"{i} Test St", city=f"City{i % 5}")
        for i in range(1, n_orders + 1)
    }
    users = {
        i: User(id=i, name=f"user-{i:04d}", address_id=i)
        for i in range(1, n_orders + 1)
    }
    orders = {
        i: Order(id=i, user_id=i, total_cents=100 * i)
        for i in range(1, n_orders + 1)
    }
    repo = OrderRepository(orders=orders, users=users, addresses=addresses)
    repo.reset_counter()
    return repo
