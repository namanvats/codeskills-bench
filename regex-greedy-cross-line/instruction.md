# Task: Fix the log-message extractor's greedy regex

The log parser walks over a text blob looking for ``<msg>…</msg>``
chunks and returning the inner text of each. When the input contains
several messages, the current implementation treats everything between
the *first* ``<msg>`` and the *last* ``</msg>`` as a single match —
swallowing the boundaries between individual messages and returning
the concatenated content as one blob.

Your task is to fix the regex so that each ``<msg>…</msg>`` pair is
matched independently, while preserving multi-line content *within*
a single message.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Preserve the public signature of ``extract_messages``.
- A single message whose body contains newlines must still be
  extracted with those newlines intact.
- Messages that appear on a single line must still be extracted.
- The fix must operate on the regex itself; do not add a post-hoc
  splitter that slices the greedy match by ``</msg><msg>``.

## Notes

- The ``re.DOTALL`` flag is still required so that ``.`` matches
  newlines inside a message body.
- The verifier runs ``tests/test_parser.py`` via ``pytest``; every
  test must pass.
