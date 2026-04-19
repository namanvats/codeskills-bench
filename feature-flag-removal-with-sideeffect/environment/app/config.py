"""Application configuration constants.

Feature flags and tuning knobs live here. Values can be overridden via
environment variables at deploy time; the values below are the in-code
defaults.
"""

import os


# --- general configuration ---------------------------------------------------

DEFAULT_PAGE_SIZE: int = int(os.getenv("APP_PAGE_SIZE", "100"))
REQUEST_TIMEOUT_SEC: float = float(os.getenv("APP_REQUEST_TIMEOUT_SEC", "30"))
MAX_EXPORT_ROWS: int = int(os.getenv("APP_MAX_EXPORT_ROWS", "100000"))


# --- feature flags -----------------------------------------------------------

# EXPERIMENTAL_EXPORT — introduced 2024-Q3 alongside the rewritten export
# pipeline. Held at canary until 2024-Q4, then 50/50, then pinned at
# 100% rollout in 2025-Q1. All traffic has been served by the new
# pipeline for the last three months.
EXPERIMENTAL_EXPORT: bool = os.getenv("APP_EXPERIMENTAL_EXPORT", "1") == "1"

# INCLUDE_DELETED — orthogonal concern, unaffected by export-flag cleanup.
INCLUDE_DELETED: bool = os.getenv("APP_INCLUDE_DELETED", "0") == "1"

# STRICT_VALIDATION — orthogonal concern.
STRICT_VALIDATION: bool = os.getenv("APP_STRICT_VALIDATION", "1") == "1"
