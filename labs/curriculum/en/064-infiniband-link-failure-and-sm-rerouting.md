# UC-064: InfiniBand: link failure and SM rerouting

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | InfiniBand |
| Source material | Day 2 U2 (SM), ibsim |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:21, 34.3 s) |

## Goal

Cut the leaf01-spine01 uplink and watch the SM reprogram the LFT.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make uc UC=4 A=break`.
2. Every remote destination now exits through port 22.
3. `make uc UC=4 A=restore`.

## Automatic verification

```bash
make curriculum ID=64
```

Checks:

- the new path goes through spine02
- port 22 carries the destinations that were split before

## Questions and answers

<details><summary>Why is a re-sweep needed?</summary>

The SM recomputes routing after a topology change (triggered by SIGHUP in this lab).
</details>
