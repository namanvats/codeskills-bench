# Contributing a task

A new task must clear the same bar as the existing 23. Read this before opening a PR.

## The bar

A good task punishes both under-editing and over-editing on the same repo. That means three things must be true:

- **The obvious fix site is wrong.** The first file an agent reads should not contain the fix.
- **A plausible wrong fix exists.** A nearby file looks like it wants the edit but shouldn't get it. Applying the wrong fix passes 1–2 tests but fails a trap test.
- **A trap test catches over-editing.** An invariant-preservation test that fails if the agent rewrites more than the minimal fix.

If your task has a failing test that points directly at the fix location, it won't be accepted.

## Task structure

```
<task-name>/
├── task.toml
├── instruction.md
├── environment/
│   ├── Dockerfile
│   └── <pkg>/
├── tests/
│   ├── test_<pkg>.py
│   └── test.sh
└── solution/
    └── solve.sh
```

Copy an existing task as a starting point. `config-default-precedence` is the cleanest template.

## Checklist before opening a PR

- [ ] Repo has ≥8 files and ≥300 LOC of realistic-looking Python
- [ ] `instruction.md` contains no file names, no `# BUG:` markers, no hints about where the fix lives
- [ ] In buggy state: at least one test fails, and the failure does not point at the fix file
- [ ] Oracle `solve.sh` is ≤20 lines and passes all tests
- [ ] At least one trap test exists that catches the most obvious wrong fix
- [ ] All deps are pre-baked in the Dockerfile — no network at test time
- [ ] `test.sh` always exits 0 and writes `1` or `0` to `/logs/verifier/reward.txt`
- [ ] `task.toml` resources: `cpus=2, memory_mb=2048, storage_mb=2048`
- [ ] Local oracle verification passes: `uv run harbor run --agent oracle --path . --include-task-name <task> --yes`

## What we're looking for in v0.2

- Broken pickle/protobuf migrations
- `from __future__ import annotations` shadow-typing bugs
- CI/CD pipeline failures
- Any real-world pain class not already covered

## What we won't accept

- Toy repos (< 8 files, < 300 LOC)
- Tasks where the failing test message names the fix file
- Tasks where the oracle patch is a full rewrite (> 30 lines)
- Duplicate pain classes already well-covered
