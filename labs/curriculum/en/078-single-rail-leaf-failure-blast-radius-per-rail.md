# UC-078: Single rail-leaf failure: blast radius per rail

| | |
|---|---|
| Level | 4 - Advanced |
| Area | AI fabric |
| Source material | UC1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:24, 10.4 s) |

## Goal

Shut every server port on leaf2 and see that only rail 2 is affected.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. On leaf2: shut swp1-4 (server ports).
2. Rail 1 keeps working; the rail 2 NICs are unreachable.

## Automatic verification

```bash
make curriculum ID=78
```

Checks:

- rail 1 is unaffected
- gpu2's rail 2 NIC is unreachable

## Questions and answers

<details><summary>What is the failure benefit of rail-optimized design?</summary>

Losing one leaf only reduces each server's bandwidth by 1/8 (one rail) instead of cutting the server off.
</details>
