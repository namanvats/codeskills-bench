"""Delivery channels that fan an event out to a subscriber group.

A :class:`Channel` ties together a name, a :class:`FilterChain`, and a
:class:`SubscriberGroup`. Calling :meth:`broadcast` runs the event
through the filter chain and then delivers it to every subscriber in
the group.
"""

from typing import Optional

from app.events import Event
from app.filters import FilterChain
from app.subscribers import SubscriberGroup
from app.utils import invoke_safely


class Channel:
    """Route events to the subscribers of a single group."""

    def __init__(
        self,
        name: str,
        group: SubscriberGroup,
        filters: Optional[FilterChain] = None,
    ):
        self.name = name
        self.group = group
        self.filters = filters if filters is not None else FilterChain()

    def broadcast(self, event: Event) -> int:
        """Deliver ``event`` to every subscriber whose filter accepts it.

        Returns the number of subscribers that received the event.
        """
        if not self.filters.accepts(event):
            return 0
        delivered = 0
        for subscriber in list(self.group.subscribers):
            invoke_safely(subscriber.notify, event)
            delivered += 1
        return delivered

    def __repr__(self) -> str:
        return f"Channel(name={self.name!r}, group={self.group.name!r})"
