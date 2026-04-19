#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/paginator.py")
text = path.read_text()

# There are two places where total // per_page is used: the paginate()
# body and the total_page_count() helper. Both must be fixed for the
# helper and the paginator to agree.

old_paginate = """    total = len(items)
    total_pages = total // per_page
"""
new_paginate = """    total = len(items)
    total_pages = (total + per_page - 1) // per_page
"""

old_helper = """    validate_pagination_params(1, per_page)
    return total_items // per_page
"""
new_helper = """    validate_pagination_params(1, per_page)
    return (total_items + per_page - 1) // per_page
"""

if old_paginate not in text:
    raise SystemExit("Expected buggy block not found in paginate()")
if old_helper not in text:
    raise SystemExit("Expected buggy block not found in total_page_count()")

text = text.replace(old_paginate, new_paginate)
text = text.replace(old_helper, new_helper)
path.write_text(text)
PY
