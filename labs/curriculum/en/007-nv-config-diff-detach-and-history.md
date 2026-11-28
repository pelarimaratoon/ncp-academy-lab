# UC-007: nv config diff, detach and history

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 3 U3 (nv config diff/history) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 1.0 s) |

## Goal

Read the pending diff and discard it without touching the system.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `nv set interface swp3 ip address 10.3.3.1/24`.
2. `nv config diff` (shows `- set:`).
3. `nv config detach`, then `nv config diff` (empty).

## Automatic verification

```bash
make curriculum ID=7
```

Checks:

- the diff shows the pending change
- detach discards the pending change

## Questions and answers

<details><summary>What happens to the system after nv config detach?</summary>

Nothing: detach only discards pending configuration that was not applied.
</details>
