# UC-061: Rail-local vs cross-rail: hop count

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | AI fabric |
| Source material | Day 1 U2 (8 rails) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:23, 5.2 s) |

## Goal

Prove that the rail-local path is 1 leaf hop and the cross-rail path is 3 hops (leaf-spine-leaf).

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `traceroute -n -s 10.1.1.1 10.1.2.1` from gpu1.
2. `traceroute -n -s 10.1.1.1 10.2.2.1`.

## Automatic verification

```bash
make curriculum ID=61
```

Checks:

- rail-local: the destination is at hop 2 (only leaf1 in between)
- cross-rail: the destination is at hop 4 (leaf, spine, leaf)

## Questions and answers

<details><summary>What is the impact on NCCL?</summary>

Rail-aligned traffic takes the shortest path; cross-rail traffic loads the spines and adds latency.
</details>
