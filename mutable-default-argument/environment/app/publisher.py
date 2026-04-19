"""High-level publisher that owns named subscriber groups.

Application code typically creates a single :class:`Publisher` at
start-up and then asks it for named groups as needed. Each named group
is expected to be independent from every other named group.
"""

from typing import Optional

from app.channels import Channel
from app.errors import UnknownGroup
from app.events import Event
from app.filters import FilterChain
from app.subscribers import SubscriberGroup


class Publisher:
    """Owns a namespace of :class:`SubscriberGroup` objects."""

    def __init__(self):
        self._groups: dict = {}

    def get_or_create_group(self, name: str) -> SubscriberGroup:
        """Return the group ``name``, creating it on first access."""
        if name not in self._groups:
            self._groups[name] = SubscriberGroup(name)
        return self._groups[name]

    def group(self, name: str) -> SubscriberGroup:
        """Return an existing group or raise :class:`UnknownGroup`."""
        if name not in self._groups:
            raise UnknownGroup(f"no subscriber group named {name!r}")
        return self._groups[name]

    def channel(
        self,
        name: str,
        *,
        filters: Optional[FilterChain] = None,
    ) -> Channel:
        """Create a :class:`Channel` that fans out to the named group."""
        return Channel(name, self.get_or_create_group(name), filters)

    def publish(self, group_name: str, event: Event) -> int:
        """Publish ``event`` to the group identified by ``group_name``."""
        return self.channel(group_name).broadcast(event)

    def group_names(self) -> list:
        return sorted(self._groups.keys())
