# Task: Migrate off the deprecated datetime.utcnow() API

Python 3.12 deprecated ``datetime.datetime.utcnow()``. The test suite
treats ``DeprecationWarning`` as an error so that the project never
ships a library call that is scheduled for removal. As soon as any
code path touches ``utcnow()``, the test it is involved in fails.

Your task is to replace every ``utcnow()`` call in the project with a
non-deprecated equivalent, **without** breaking the one site that
depends on naive (tz-unaware) datetime arithmetic.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Preserve the public signatures of every function the tests use:
  ``record_event``, ``issue_token``, ``current_report_window``,
  ``hours_since_reference``.
- The module-level reference datetime in ``app.local_offset`` must
  keep its naive shape — several callers subtract it from other
  naive datetimes and expect the result to still be a ``timedelta``.
- Do not suppress or filter ``DeprecationWarning`` globally.
- The fix must work under Python 3.12.

## Notes

- The 3.12-safe replacement for ``datetime.utcnow()`` is
  ``datetime.now(timezone.utc)``. To keep a value naive, call
  ``.replace(tzinfo=None)`` on the result.
- The verifier runs ``tests/test_time.py`` via ``pytest``; every
  test must pass.
