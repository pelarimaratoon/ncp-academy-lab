# UC-069: Two-tier fat tree capacity

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | Design |
| Source material | Day 1 U2 (2K rail pod) |
| Type | CALC, computed and verified in Python |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the maximum endpoint count of a non-blocking two-tier fat tree built from 64-port switches.

## Steps

1. Leaf: 32 ports down, 32 up.
2. Spine: 64 ports; the maximum number of leaves = 64.
3. Endpoints = leaves x 32.

## Solution

Verified expression: `64*32` = **2048**

```
64 leaves x 32 downlinks = 2048 endpoints (equal to one 2K rail POD per rail)
```

## Automatic verification

```bash
make curriculum ID=69
```

## Questions and answers

<details><summary>How do you scale beyond that?</summary>

Add a core tier (three tiers) or use many PODs as in the 8 POD x 2K rail design.
</details>
