"""Event value-types used by the notification subsystem.

An :class:`Event` is a small immutable record that flows through the
dispatch pipeline. The :class:`EventType` enum labels events so that
filters and subscribers can decide whether to react.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EventType(str, Enum):
    """The built-in set of event types.

    Downstream code may define additional types, but the subsystem's
    filtering and routing logic is only aware of the values listed here.
    """

    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    HEARTBEAT = "heartbeat"


@dataclass(frozen=True)
class Event:
    """A single event delivered to subscribers.

    ``payload`` is read-only by convention; downstream code should not
    mutate it. Use :meth:`with_payload` to produce a copy with a
    replaced payload instead.
    """

    type: EventType
    source: str
    payload: dict = field(default_factory=dict)

    def with_payload(self, payload: dict) -> "Event":
        return Event(type=self.type, source=self.source, payload=dict(payload))

    def describe(self) -> str:
        return f"{self.source}:{self.type.value}"


def is_terminal(event: Event) -> bool:
    """Return ``True`` for events that end a resource's lifecycle."""
    return event.type is EventType.DELETED
