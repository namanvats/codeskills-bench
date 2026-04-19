"""Seed helpers used by tests."""

from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.db import make_engine, session_factory
from app.models import User


SEED_USERS = [
    {"id": 1, "name": "alice", "email": "alice@example.com", "role": "admin"},
    {"id": 2, "name": "bob", "email": "bob@example.com", "role": "editor"},
    {"id": 3, "name": "cat", "email": "cat@example.com", "role": "viewer"},
    {"id": 4, "name": "dave", "email": "dave@example.com", "role": "viewer"},
    {"id": 5, "name": "eve", "email": "eve@example.com", "role": "editor"},
]


def seed(engine: Engine) -> Session:
    Session_ = session_factory(engine)
    session = Session_()
    session.add_all([User(**row) for row in SEED_USERS])
    session.commit()
    return session


def fresh_seeded_session() -> Session:
    engine = make_engine()
    return seed(engine)
