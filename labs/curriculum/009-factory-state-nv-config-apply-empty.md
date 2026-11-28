# UC-009: Factory state: nv config apply empty

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 4 lab guide Practice 1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 1.0 s) |

## Goal

Return a switch to an empty configuration before starting a new lab.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Enable swp1: `nv set interface swp1; nv config apply`.
2. `nvl reset` (equivalent to `nv config apply empty`).
3. Make sure swp1 is DOWN again.

## Automatic verification

```bash
make curriculum ID=9
```

Checks:

- after the reset swp1 is admin-down again

## Questions and answers

<details><summary>Why start from an empty configuration?</summary>

Leftover configuration is a frequent cause of lab results that cannot be reproduced.
</details>
