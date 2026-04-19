# Task: Make the fixture reset helper actually reset the fixture store

The project's tests rely on a module-level helper,
``fixture_store.clear_all``, to wipe the on-disk fixture state between
test runs. At some point the body of ``clear_all`` was gutted and the
helper is now a no-op — persisted state from one session leaks into
the next, and tests that assume a clean slate fail.

Your task is to restore ``clear_all`` so it truly resets the fixture
store, and to ensure every related invariant keeps holding.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Preserve the public signatures of every function in
  ``fixture_store`` (``initialize``, ``insert``, ``count``, ``all``,
  ``clear_all``).
- After ``clear_all`` returns, the store must report zero entries
  whether queried from the same process or a brand-new one.
- Do not make ``insert`` or ``count`` do extra work to compensate
  for a missing reset — fix the reset.
- Other modules in the package must keep working unchanged.

## Notes

- The fixture store persists to a file whose path is exposed as
  ``fixture_store.FIXTURE_DB_PATH``.
- The verifier runs ``tests/test_fixture_store.py`` via ``pytest``;
  every test must pass.
