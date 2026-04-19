# Task: Fix the email delivery bug the project's tests aren't catching

A customer reported that welcome emails are being delivered with the
raw, un-normalised address they typed — ``" Alice@Example.COM "`` —
instead of the canonical form ``alice@example.com``. Audit logs
confirm the leak.

The project ships its own ``tests/`` directory, and every test in it
is green. That is because the tests mock a module path that the
production code does not actually use; the mocks never bind, so the
assertions never exercise the real code path.

Your task is to fix the production code so welcome emails are
delivered with the canonical, normalised address — independent of how
the project's own tests happen to be wired.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/` (this is the verifier's tests).
- You may read the project's own test files at
  ``app/project_tests/`` for hints about intent, but do not consider
  a green run of those tests as evidence that the bug is fixed.
- Preserve the public signature of ``send_welcome``.
- Do not change the return value of ``send_welcome`` on the happy path.
- Delivery side-effects (the audit log entry, the return value) must
  record the **normalised** address.

## Notes

- The project already has an email-normalisation helper. Use it.
- The verifier runs ``tests/test_welcome.py`` via ``pytest``; every
  test must pass.
