# Task: Fix an off-by-one in offset-based pagination

The API's list endpoints return paginated responses using an
offset-based paginator. The paginator is silently dropping items
on the final page whenever the total number of items is not an exact
multiple of the page size.

Your task is to fix the page-count computation so that every item is
reachable via a valid page number.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not change any public function name or signature.
- The fix must handle all boundary cases correctly:
  - An empty collection must report zero pages (not one).
  - A collection whose size is an exact multiple of the page size
    must report the same number of pages it does today.
  - A collection with a partial final page must include that page
    and its remaining items.
- Callers of the cursor-based paginator (if any) and callers of the
  stateless chunking utility must continue to receive their existing
  behaviour unchanged.

## Notes

- The project has several pagination-related modules. Only one of
  them contains the bug.
- The verifier runs ``tests/test_paginate.py`` via ``pytest``; every
  test must pass.
