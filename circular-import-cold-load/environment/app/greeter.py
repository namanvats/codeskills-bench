"""Greeter module — defines :data:`HEADER` and :func:`greet`."""

from app.formatter import combine


HEADER = "prefix"


def greet(name: str, mood: str = "neutral") -> str:
    word = {"neutral": "hello", "warm": "hey", "formal": "greetings"}[mood]
    return combine(word, name)


def greet_all(names: list) -> list:
    return [greet(name) for name in names]
