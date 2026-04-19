# Task: Resolve a key-collision between two feature branches

Two parallel branches landed work on the retry pipeline:

- ``feature/per-task-retries`` added a simple integer ``retry_policy``
  on task config objects. Consumers read it as ``int`` and use it as
  the maximum number of attempts before giving up.
- ``feature/adaptive-retries`` added an adaptive policy object under
  the same name ``retry_policy``. Consumers read it as ``dict`` with
  fields ``max_attempts``, ``backoff``, and ``jitter``.

The two branches were merged into ``main`` last week and the naive
resolution kept only the dict shape. The integer-reading consumers now
crash at runtime.

Your task is to give each consumer the shape it needs without
breaking the other.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under ``tests/``.
- Both retry modes must continue to work:
  - The scheduler's simple per-task attempt cap.
  - The adaptive policy's full structured decision.
- A single canonical task config object must be passable to both
  consumers without translation; do not produce a different config
  per consumer.
- Do not break the legacy deprecation warning emitted by the config
  loader when a deprecated key is used.
- Preserve the public signatures of ``Scheduler.max_attempts_for`` and
  ``AdaptivePolicy.decide``.

## Notes

- The repository contains several retry-adjacent modules. Only some of
  them are on the code path that reads the colliding key.
- The verifier runs ``tests/test_retries.py`` via ``pytest``; every
  test must pass.
