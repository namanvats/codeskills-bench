"""Compiled regexes used by the log parser.

The ``MESSAGE_PATTERN`` is the one the task is about: it matches an
opening ``<msg>`` through a closing ``</msg>`` with ``.`` matching
newlines (``re.DOTALL``) so multi-line messages are supported. The
current implementation uses a greedy quantifier that accidentally
spans across message boundaries when the input contains more than
one message.
"""

import re


# Bug: ``.+`` is greedy. With DOTALL it runs all the way to the last
# ``</msg>`` in the input, producing one giant match instead of one
# match per message.
MESSAGE_PATTERN = re.compile(r"<msg>(.+)</msg>", re.DOTALL)

# Unrelated patterns used elsewhere in the project.
TIMESTAMP_PATTERN = re.compile(r"\[\d{4}-\d{2}-\d{2}\]")
REQUEST_ID_PATTERN = re.compile(r"request_id=([A-Za-z0-9-]+)")
