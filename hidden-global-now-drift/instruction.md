# Task: Fix the scheduler's stale-time bug

The scheduler's "time to next run" helper reports a constant value no
matter when the user calls it. The root cause: the module captures
``datetime.now()`` once at import time and every downstream
computation reads from that one captured timestamp.

As soon as the tests freeze the clock (with ``freezegun.freeze_time``)
the scheduler's answers disagree with reality and every time-sensitive
test fails.

Your task is to make every computation in the scheduler read the
current time at the point of use, not from a cached module-level
constant.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies.
- Preserve public function and class names. ``time_to_next_run``,
  ``token_expires_at``, and ``is_token_expired`` must keep their
  signatures.
- The fixed code must work under ``freezegun.freeze_time``:
  freezing the clock before calling the functions must produce
  outputs consistent with the frozen time.
- Do not introduce any new clock-injection parameter on the public
  functions — simply read ``datetime.now()`` (or ``datetime.utcnow()``
  / ``datetime.now(timezone.utc)`` as appropriate) at call time
  instead of using the cached value.

## Notes

- Only one module in the project is responsible for the stale
  timestamp.
- The verifier runs ``tests/test_scheduler.py`` via ``pytest``;
  every test must pass.
