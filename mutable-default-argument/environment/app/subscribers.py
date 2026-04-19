"""Named groups of subscribers for fan-out notification delivery.

A :class:`SubscriberGroup` is a collection of subscriber objects that
share a single name. Callers can subscribe new recipients, look up the
current membership, and hand the group to a :class:`app.channels.Channel`
for broadcast.

Each group is intended to be *independent*: constructing two groups
without explicitly passing a list of subscribers should produce two
empty, isolated groups.
"""

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Subscriber:
    """A lightweight recipient used by the notification tests.

    Each subscriber records the events it has been notified about so
    that downstream code (and the test suite) can verify delivery.
    """

    name: str
    notifications: list = field(default_factory=list)

    def notify(self, event) -> None:
        self.notifications.append(event)


class SubscriberGroup:
    """A named group of subscribers."""

    def __init__(self, name: str, subscribers: list = []):
        self.name = name
        self.subscribers = subscribers

    def subscribe(self, subscriber: Subscriber) -> None:
        """Add ``subscriber`` to this group."""
        self.subscribers.append(subscriber)

    def unsubscribe(self, subscriber: Subscriber) -> None:
        """Remove ``subscriber`` from this group if present."""
        if subscriber in self.subscribers:
            self.subscribers.remove(subscriber)

    def size(self) -> int:
        """Return the current number of subscribers."""
        return len(self.subscribers)

    def snapshot(self) -> list:
        """Return a shallow copy of the current subscribers."""
        return list(self.subscribers)

    def __repr__(self) -> str:
        return f"SubscriberGroup(name={self.name!r}, size={self.size()})"


def build_subscriber(name: str) -> Subscriber:
    """Convenience factory used by the test helpers and by example code."""
    return Subscriber(name=name)
