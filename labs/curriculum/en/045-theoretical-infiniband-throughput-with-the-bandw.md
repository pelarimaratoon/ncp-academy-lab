# UC-045: Theoretical InfiniBand throughput with the bandwidth factor

| | |
|---|---|
| Level | 2 - Basic |
| Area | Performance |
| Source material | Day 5 Basic Performance Training |
| Type | CALC, computed and verified in Python |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the maximum bandwidth of a 400G port from the header overhead.

## Steps

1. IB: overhead LRH8 + BTH12 + RETH16 + ICRC4 + VCRC2 = 42 B; MTU 4092.
2. Bandwidth = 400 x MTU / (MTU + overhead).

## Solution

Verified expression: `400*4092/(4092+42)` = **395.94**

```
IB: 400 x 4092/4134 = 395.9 Gbps (material: 396)
IPoIB: 400 x 2044/(2044+66) = 387.5
RoCE: 400 x 1024/(1024+82) = 370.3
TCP: 400 x 1460/(1460+82) = 378.7
```

## Automatic verification

```bash
make curriculum ID=45
```

## Questions and answers

<details><summary>Why is RoCE lower than IB at a different MTU?</summary>

Larger header overhead (82 B vs 42 B) and an MTU of 1024 lowers the payload ratio.
</details>
