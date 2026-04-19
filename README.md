# codeskills-bench

23 small Python tasks modeled on the code changes engineers refuse to hand to AI today — dependency migrations, merge conflicts, compliance-preserving refactors, and the subtle bugs that CI pretends to catch but doesn't.

**Published dataset:** [nvats/codeskills-bench@v0.1](https://registry.harborframework.com/datasets/nvats/codeskills-bench) · Harbor-native · 23/23 oracle-solvable · MIT license

## What's in here

Each task folder contains:

```
<task-name>/
├── task.toml          # Harbor task manifest (resources, timeout)
├── instruction.md     # What the agent sees — no file hints, no BUG: markers
├── environment/
│   ├── Dockerfile     # Pre-baked deps, source code
│   └── <pkg>/         # The Python repo (8–10 files, 300–500 LOC)
├── tests/
│   ├── test_<pkg>.py  # Pytest suite incl. trap tests
│   └── test.sh        # Verifier shim (writes reward to /logs/verifier/reward.txt)
└── solution/
    └── solve.sh       # Oracle: minimal patch that passes all tests
```

## Run it

Requires [Harbor](https://harborframework.com).

```bash
# Oracle verification (all 23 tasks)
uv run harbor run --agent oracle -d nvats/codeskills-bench@v0.1 --yes

# Your own agent
uv run harbor run -c config.yaml -d nvats/codeskills-bench@v0.1 --yes
```

## Design rules

Every task follows six rules:

1. The obvious edit site is wrong — rewards tracing, not pattern-matching
2. A plausible wrong fix exists nearby — rewards reading intent
3. Every task ships a trap test — catches over-editing
4. ≥8 files, ≥300 LOC — `cat *.py` is not a strategy
5. Instructions never leak file names
6. Oracle patches are 1–3 lines

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT
