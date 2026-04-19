"""User repository with ORM-based lookups (already SQLAlchemy 2.0 compatible)."""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import UserNotFound
from app.models import User


class UserRepository:
    """Thin ORM wrapper over :class:`Session`."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, user_id: int) -> User:
        user = self._session.get(User, user_id)
        if user is None:
            raise UserNotFound(f"no user with id={user_id}")
        return user

    def list_all(self) -> List[User]:
        stmt = select(User).order_by(User.id)
        return list(self._session.execute(stmt).scalars())

    def find_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        return self._session.execute(stmt).scalar_one_or_none()
