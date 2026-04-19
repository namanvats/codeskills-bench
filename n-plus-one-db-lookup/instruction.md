# Task: Fix an N+1 lookup pattern in the order report

The order-report generator issues one database lookup per row for each
of three joined entities. At 50 rows that is 150 round trips, at 100
rows it is 300. Production has been paging on report latency; the
ticket is to cut the lookup count to a small constant without
changing the shape of the returned report.

Your task is to rewrite the inner loop so that the report issues at
most a small, fixed number of lookups regardless of how many order
ids are passed in.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not change the public signature of ``OrderReport.generate`` or
  the shape of the rows it returns.
- The returned rows must preserve the order of the input ``order_ids``.
- Missing order / user / address ids must still raise the same
  errors they do today.
- Do not rely on a "load everything" query — the verifier rejects
  implementations that fetch every row in the repository; you must
  fetch only the rows you need.

## Notes

- The repository layer already exposes helpers that accept a list of
  ids and return them in one call. Use them.
- The verifier runs ``tests/test_report.py`` via ``pytest``; every
  test must pass.
