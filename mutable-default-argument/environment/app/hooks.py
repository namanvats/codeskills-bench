"""Process-wide hook registry used by the notification subsystem.

Hooks are callables that downstream modules register against a string
name; the registry is *intentionally* shared across all instances and
across module reloads, because hooks represent global extension points
(for example, a metrics hook installed by the application at start-up
must remain visible to every subsequent ``Publisher`` created in the
process).

This is the one place in the notification package where shared
cross-instance state is the correct design. Do not convert the
class-level registry to per-instance state — doing so breaks the
extension-point contract and the tests that verify it.
"""

from typing import Callable, Optional

from app.errors import DuplicateHook


HookFn = Callable[..., None]


class HookRegistry:
    """A class-level registry of named hooks.

    Instances share the same underlying storage by design; ``register``
    and ``get`` operate on the class attribute directly so that every
    instance sees every registration made anywhere in the process.
    """

    _hooks: dict = {}

    def register(self, name: str, fn: HookFn, *, replace: bool = False) -> None:
        if not replace and name in self._hooks:
            raise DuplicateHook(f"hook {name!r} already registered")
        self.__class__._hooks[name] = fn

    def get(self, name: str) -> Optional[HookFn]:
        return self._hooks.get(name)

    def names(self) -> list:
        return sorted(self._hooks.keys())

    def unregister(self, name: str) -> None:
        self.__class__._hooks.pop(name, None)

    def clear(self) -> None:
        """Remove every registered hook. Intended for test isolation only."""
        self.__class__._hooks.clear()
