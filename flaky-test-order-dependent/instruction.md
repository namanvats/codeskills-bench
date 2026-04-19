# Task: Fix a flaky, order-dependent test suite

The project's test suite is flaky: the tests pass when `pytest` happens to
run them in one order, but fail when they run in another. CI randomizes
test order and the failures are intermittent.

The tests themselves are correct — they accurately describe the
behaviour the project promises. The flakiness comes from production
code that shares state across test boundaries.

Your task is to locate and remove the source of the leakage so that
the entire suite passes in **every** test-file ordering.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not reorder tests or disable test-ordering randomization as a
  "fix" — the underlying leakage must be resolved.
- Do not change any public API or function signature unless strictly
  necessary.
- Preserve existing public contracts. In particular:
  - The cache is an optimization: callers of the load API should
    receive an independent object each time they load.
  - Explicit "update" APIs must continue to persist changes for
    subsequent loads.
  - Nested structures inside a loaded object (lists, sub-dicts) must
    not be shared across callers either.
- Other caches in the project may be intentionally shared across
  instances; do not alter those.

## Notes

- The project contains several cache-related modules. Only one of
  them is responsible for the leakage.
- The verifier runs the test suite in two different file orderings.
  Both orderings must produce a fully green run.
