# UC-060: Rail fabric: BGP and BFD ready

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | AI fabric |
| Source material | Day 1 U2 (rail-optimized), Day 2 U2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:23, 0.2 s) |

## Goal

Make sure the rail-optimized underlay (4 rail leaves, 2 spines) is fully up.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make uc UC=1 A=up` and wait about 20 seconds.
2. Every leaf: 2 peers; spines: 4 peers; BFD up.

## Automatic verification

```bash
make curriculum ID=60
```

Checks:

- leaf1: 2 uplinks Established
- spine1: 4 peers Established
- BFD up

## Questions and answers

<details><summary>Why 4 rail leaves and not 2?</summary>

One leaf per rail: NIC N of every server always goes to leaf N, so rail-aligned traffic stays local to one leaf.
</details>
