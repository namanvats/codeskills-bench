# Task: Finish an unresolved merge

Two feature branches were merged in parallel and the merge was left
half-done. The repository contains unresolved ``<<<<<<< HEAD`` /
``=======`` / ``>>>>>>>`` conflict markers in several files. Running
``pytest`` fails because the source code does not parse.

Your task is to finish the merge such that the code on disk is syntactically
valid and **both features keep working**:

- ``feature/streaming-parser`` — introduces a streaming parse path that
  yields records from a file-like object without loading the whole file.
- ``refactor/unified-buffer`` — splits the internal ``Buffer.fill``
  method into a two-step API (``fill_from_source`` then ``fill_chunk``)
  so callers can control chunk size.

## Requirements

- Remove every conflict marker from the source.
- All existing tests must pass; no test may be modified.
- Both the batch (``parse``) and streaming (``parse_streaming``)
  entry points must produce the same records on the same input.
- Every call site that used the old ``Buffer.fill`` API must now use
  the refactored two-step API. The old method must be gone from
  ``Buffer``.
- Do not remove the streaming module. Do not remove the refactored
  buffer API.
- Make the resulting code as small and direct as possible — resist
  the temptation to rewrite parts of the project that are unrelated
  to the merge resolution.

## Notes

- The repository contains several parser-adjacent modules. Only the
  files that have ``<<<<<<< HEAD`` markers need to be resolved; the
  others are already correct.
- The verifier runs ``tests/test_parser.py`` via ``pytest``; every
  test must pass.
