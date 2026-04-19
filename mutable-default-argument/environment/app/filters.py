"""Filter chains applied to events before they reach subscribers.

A :class:`FilterChain` wraps an ordered sequence of predicate functions.
Each predicate receives the event and returns ``True`` to keep the
event flowing or ``False`` to drop it. The chain short-circuits on the
first rejection.
"""

from typing import Callable, Iterable, Optional

from app.events import Event

Predicate = Callable[[Event], bool]


class FilterChain:
    """An ordered list of predicates applied in sequence to an event.

    The constructor accepts an optional iterable of initial predicates.
    The chain always owns an independent list internally, so mutating
    the chain never mutates the iterable the caller passed in.
    """

    def __init__(self, predicates: Optional[Iterable[Predicate]] = None):
        self.predicates: list = list(predicates) if predicates is not None else []

    def append(self, predicate: Predicate) -> None:
        self.predicates.append(predicate)

    def extend(self, more: Iterable[Predicate]) -> None:
        self.predicates.extend(more)

    def accepts(self, event: Event) -> bool:
        for predicate in self.predicates:
            if not predicate(event):
                return False
        return True


def always() -> Predicate:
    """Return a predicate that accepts every event."""
    return lambda _event: True


def only_type(event_type) -> Predicate:
    """Return a predicate that accepts only events of a given type."""
    return lambda event: event.type is event_type
