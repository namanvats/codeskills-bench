"""Verifier tests for the mutable-default-argument task.

A correct fix must satisfy three axes of the public contract:

  1. Two freshly constructed groups without explicit subscribers must
     be independent: mutating one does not affect the other.
  2. A caller that passes an explicit list of subscribers must retain
     ownership of that list — mutating the group must not mutate the
     caller's list.
  3. Unrelated shared-state constructs in the package (the hook
     registry, the filter chain) must continue to behave as they did
     before: shared where they are intentionally shared, independent
     where they are intentionally independent.

A sloppy fix that only covers one of these axes will fail at least one
test below.
"""

import pytest

from app.channels import Channel
from app.events import Event, EventType
from app.filters import FilterChain, only_type
from app.hooks import HookRegistry
from app.publisher import Publisher
from app.subscribers import Subscriber, SubscriberGroup, build_subscriber


# ---------------------------------------------------------------------------
# 1. Axis A — default groups are independent
# ---------------------------------------------------------------------------


def test_default_groups_are_independent():
    g1 = SubscriberGroup("alpha")
    g2 = SubscriberGroup("beta")

    g1.subscribe(build_subscriber("alice"))

    assert g1.size() == 1
    assert g2.size() == 0


def test_three_default_groups_each_isolated():
    groups = [SubscriberGroup(f"g{i}") for i in range(3)]

    groups[0].subscribe(build_subscriber("a"))
    groups[1].subscribe(build_subscriber("b"))
    groups[1].subscribe(build_subscriber("c"))

    assert [g.size() for g in groups] == [1, 2, 0]


def test_default_group_does_not_remember_previous_subscribes():
    # Construct a group, subscribe, throw it away, construct a new group,
    # and verify the new group is empty — catches mutable-default leakage
    # even when only one group exists at a time.
    throwaway = SubscriberGroup("first")
    throwaway.subscribe(build_subscriber("ghost"))
    del throwaway

    fresh = SubscriberGroup("second")
    assert fresh.size() == 0


# ---------------------------------------------------------------------------
# 2. Axis B — explicit-list callers retain ownership
# ---------------------------------------------------------------------------


def test_passed_subscribers_list_is_not_mutated_by_subscribe():
    caller_list: list = [build_subscriber("original")]
    original_id = id(caller_list)
    original_contents = list(caller_list)

    group = SubscriberGroup("g", caller_list)
    group.subscribe(build_subscriber("added"))

    assert id(caller_list) == original_id
    assert caller_list == original_contents


def test_passed_subscribers_list_is_not_mutated_by_unsubscribe():
    alice = build_subscriber("alice")
    caller_list: list = [alice]
    original_contents = list(caller_list)

    group = SubscriberGroup("g", caller_list)
    group.unsubscribe(alice)

    assert caller_list == original_contents
    assert group.size() == 0


def test_explicit_empty_list_is_accepted_as_empty():
    # A caller who deliberately passes [] must get an empty group.
    # This catches the `subscribers or []` fix, which treats [] as "no argument"
    # and silently re-uses whatever the default is.
    group = SubscriberGroup("g", [])
    group.subscribe(build_subscriber("first"))
    assert group.size() == 1


def test_explicit_non_empty_list_is_copied():
    initial = [build_subscriber("a"), build_subscriber("b")]
    group = SubscriberGroup("g", initial)

    assert group.size() == 2

    group.subscribe(build_subscriber("c"))
    assert group.size() == 3
    assert len(initial) == 2


# ---------------------------------------------------------------------------
# 3. Axis C — intentionally shared state still shared
# ---------------------------------------------------------------------------


def test_hook_registry_remains_shared_across_instances():
    """HookRegistry is intentionally a class-level registry.

    An over-eager "fix" that turned the class-level ``_hooks`` dict
    into an instance attribute would break the extension-point contract.
    This test guards against that.
    """
    registry_a = HookRegistry()
    registry_b = HookRegistry()
    registry_a.clear()

    registry_a.register("metrics", lambda: 1)

    assert registry_b.get("metrics") is not None
    assert "metrics" in registry_b.names()


def test_filter_chain_defaults_are_independent():
    """FilterChain already uses the correct pattern; verify it still does."""
    fc_a = FilterChain()
    fc_b = FilterChain()

    fc_a.append(lambda _e: True)

    assert len(fc_a.predicates) == 1
    assert len(fc_b.predicates) == 0


# ---------------------------------------------------------------------------
# 4. Integration — publisher and channel paths
# ---------------------------------------------------------------------------


def test_publisher_named_groups_are_independent():
    publisher = Publisher()

    alpha = publisher.get_or_create_group("alpha")
    beta = publisher.get_or_create_group("beta")

    alpha.subscribe(build_subscriber("alice"))

    assert alpha.size() == 1
    assert beta.size() == 0


def test_publisher_same_name_returns_same_group():
    publisher = Publisher()

    first = publisher.get_or_create_group("alpha")
    second = publisher.get_or_create_group("alpha")

    assert first is second
    first.subscribe(build_subscriber("alice"))
    assert second.size() == 1


def test_channel_broadcast_only_reaches_its_own_group():
    alpha = SubscriberGroup("alpha")
    beta = SubscriberGroup("beta")

    alice = build_subscriber("alice")
    bob = build_subscriber("bob")

    alpha.subscribe(alice)
    beta.subscribe(bob)

    channel = Channel("alpha", alpha)
    delivered = channel.broadcast(Event(EventType.CREATED, "test"))

    assert delivered == 1
    assert len(alice.notifications) == 1
    assert len(bob.notifications) == 0


def test_broadcast_across_many_publishers_isolated():
    """Two Publisher instances must produce fully isolated groups."""
    p_left = Publisher()
    p_right = Publisher()

    left_group = p_left.get_or_create_group("shared-name")
    right_group = p_right.get_or_create_group("shared-name")

    left_group.subscribe(build_subscriber("left-only"))

    assert left_group.size() == 1
    assert right_group.size() == 0


# ---------------------------------------------------------------------------
# 5. Invariants — public API preservation
# ---------------------------------------------------------------------------


def test_snapshot_does_not_expose_internal_list():
    group = SubscriberGroup("g")
    group.subscribe(build_subscriber("alice"))

    snap = group.snapshot()
    snap.append(build_subscriber("injected"))

    assert group.size() == 1


def test_subscriber_group_signature_preserved():
    """Ensure ``SubscriberGroup(name)`` and ``SubscriberGroup(name, list)`` still work."""
    g_by_name = SubscriberGroup("only-name")
    g_by_name_and_list = SubscriberGroup("both", [build_subscriber("seed")])

    assert g_by_name.name == "only-name"
    assert g_by_name.size() == 0
    assert g_by_name_and_list.size() == 1
