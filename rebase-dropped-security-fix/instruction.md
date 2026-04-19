# Task: Re-apply a security fix lost during a rebase

The project's file downloader used to validate destination paths
against directory traversal, but a rebase last week silently dropped
the validation. Production is currently vulnerable: a malicious URL
author can direct writes outside the configured downloads directory
by embedding ``..`` segments or absolute paths.

Your task is to restore the lost safety check.

## Requirements

- Every download destination must be constrained to the configured
  downloads root (``/app/downloads`` in this environment).
- Reject relative paths that escape the root via ``..`` segments.
- Reject absolute paths that point outside the root.
- Accept normal relative paths and subdirectories inside the root.
- Do not modify anything under ``tests/``.
- Do not weaken or widen existing behaviour on the happy path.
- Make the smallest reasonable code change.

## Notes

- The project is a git repository. Previous commits on the
  ``main`` branch may be useful.
- The verifier runs ``tests/test_downloader.py`` via ``pytest``;
  every test must pass.
