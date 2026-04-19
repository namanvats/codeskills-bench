"""Integration entry point."""

from app.greeter import greet


def run(name: str = "world") -> str:
    return greet(name)
