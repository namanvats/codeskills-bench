# Task: Remove the EXPERIMENTAL_EXPORT feature flag

The ``EXPERIMENTAL_EXPORT`` feature flag has been at 100% rollout for
three months. It is now blocking cleanup work and needs to be removed.

Your task:

  1. Delete the ``EXPERIMENTAL_EXPORT`` flag from the configuration
     module.
  2. Consolidate every call site that branches on the flag into a
     single clean code path that matches the *enabled* behaviour.
  3. Preserve every documented side-effect that the legacy branch
     currently performs — including any compliance, audit, or
     lineage-recording calls. If the legacy branch does something the
     new branch does not, the new code must still do it after cleanup.
  4. Drop references to modules that are no longer needed once the
     flag is gone.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Preserve every public function name and signature.
- Do not introduce duplicate side-effects: a side-effect that used to
  run once per call must still run exactly once per call.
- The ``record_access`` audit call must continue to fire on every
  export, as it does today.
- The verifier runs ``tests/test_export.py`` via ``pytest``; all tests
  must pass.

## Notes

- The project has several export-related modules. Only one of them
  actually references the flag.
- Compliance-relevant comments in the source code identify which
  side-effects must survive the cleanup. Read them.
