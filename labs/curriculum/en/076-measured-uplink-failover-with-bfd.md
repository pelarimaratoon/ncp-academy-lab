# UC-076: Measured uplink failover with BFD

| | |
|---|---|
| Level | 4 - Advanced |
| Area | AI fabric |
| Source material | Day 4 U12 (BFD), UC1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:24, 20.8 s) |

## Goal

Cut the active uplink while traffic runs and measure the outage.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `python3 validation/usecases.py uc1-failover`.
2. Result: an outage of hundreds of ms.

## Automatic verification

```bash
make curriculum ID=76
```

Checks:

- outage <= 2 seconds (BFD)

## Questions and answers

<details><summary>How can it be made shorter?</summary>

More aggressive BFD timers (e.g. 100 ms x 3) and fast local ECMP (prefix-independent convergence).
</details>
