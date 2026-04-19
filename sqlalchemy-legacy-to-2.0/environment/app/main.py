"""Integration entry point."""

from app.db import make_engine, session_factory
from app.fixtures import seed
from app.reports import ReportGenerator
from app.repository import UserRepository


def build_stack(url: str = "sqlite:///:memory:"):
    engine = make_engine(url)
    session = seed(engine)
    return engine, session, UserRepository(session), ReportGenerator(engine)
