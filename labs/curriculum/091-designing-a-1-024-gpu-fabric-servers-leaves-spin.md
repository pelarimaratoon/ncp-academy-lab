# UC-091: Designing a 1,024-GPU fabric: servers, leaves, spines

| | |
|---|---|
| Level | 5 - Expert |
| Area | Design |
| Source material | Day 1 U2 (reference architecture) |
| Type | CALC, computed and verified in Python |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the requirements of a non-blocking compute fabric for 1,024 GPUs with 64-port switches.

## Steps

1. An HGX server = 8 GPUs -> number of servers.
2. Every GPU uses 1 port; a leaf has 32 ports down -> number of leaves.
3. Non-blocking: 32 uplinks per leaf; spine has 64 ports -> number of spines.

## Solution

Verified expression: `[1024//8, 1024//32, 1024//32*32//64]` = **[128, 32, 16]**

```
servers = 1024/8 = 128;  leaves = 1024/32 = 32;  spines = (32 leaves x 32 uplinks)/64 ports = 16
Total compute ports = 1024 + 1024 leaf-spine cables. Note: a rail-optimized design splits the leaves per rail (8 rails), so 32 leaves = 8 rails x 4 leaves per rail.
```

## Automatic verification

```bash
make curriculum ID=91
```

## Questions and answers

<details><summary>What if 2:1 oversubscription is allowed?</summary>

A leaf of 43 down : 21 up; the number of spines drops by about half but cross-rail collectives can stall; avoid it for large-scale training.
</details>
