# Contributing

Thanks for helping. Small, focused pull requests are the easiest to review.

## Setup
```bash
make test          # unit tests: nv-lite, course content, UI server, Markdown renderer (no Docker needed)
make content       # validate the course content (units, quizzes, glossary, commands)
make build && make up
make curriculum ID=103   # verify one exercise against the live lab
```

## Adding or changing a lesson
See [academy/README.md](academy/README.md) for the unit format, the quiz rules, and the content rules.

## Adding an exercise (use case)
1. Add a `U(...)` spec to the right `curriculum/level*.py` file.
2. Give it automatic `checks`; if it cannot run on a laptop, mark it `DRILL` or `THEORY` and say so.
3. Map it to at least one lesson through the unit's `practice:` list (`make content` checks this).
4. `make curriculum ID=<n>` must pass; then run `make curriculum-docs` to regenerate `labs/curriculum/`.

## Rules
- Be honest about limits: anything simulated or modelled must say so in the exercise and in the docs.
- Do not add NVIDIA training material, slides, credentials, or licensed software. Write in your own words.
- Run `make test` and `make content` before you open a pull request.
