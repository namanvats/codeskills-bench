# Task: Invalidate the user cache on write

Users who update their profile sometimes see their old values on the
next read. Reads take a fast path through an in-memory cache; writes
hit the underlying store but do not tell the cache that the entry it
holds is now out of date. Subsequent reads return the stale cached
value until the TTL expires.

Your task is to make writes invalidate the cached entry so the very
next read observes the new value.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Preserve the public signatures of every function in
  ``app.service`` and ``app.cache``.
- The TTL-based expiry must continue to work — do not disable or
  shorten TTL to work around the staleness bug.
- Cache lookups for other users must continue to hit the cache. Do
  not flush the entire cache on every write; only invalidate the
  entry that was actually written.
- ``delete_profile`` must also invalidate the cache.

## Notes

- The cache module already exposes an ``invalidate`` method. Use it.
- The verifier runs ``tests/test_cache.py`` via ``pytest``; every
  test must pass.
