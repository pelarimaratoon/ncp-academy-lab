# Contributing

Thanks for helping. Small, focused pull requests are easiest to review.

## Setup
```bash
make test          # nv-lite unit tests, no Docker needed
make build && make up
make curriculum ID=103   # verify one use case against the live lab
```

## Adding a use case
1. Add a `U(...)` spec to `curriculum/level*.py` (Indonesian) and an `E(...)` overlay to `curriculum/en*.py` (English).
2. Give it automatic `checks`; if it cannot run on a laptop, mark it `DRILL`/`TEORI` and say so.
3. `make curriculum ID=<n>` must pass, then `make curriculum-docs` to regenerate `labs/curriculum/`.

## Rules
- Be honest about limits: anything simulated or modelled must say so in the use case and docs.
- Do not add NVIDIA training material, slides, credentials or licensed software. Write guides in your own words.
- Run `make test` before opening a PR.
