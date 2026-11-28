# UC-115: NCCL all-reduce algbw and busbw

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Distributed compute |
| Source material | Day 1 U1-U2 (NCCL) |
| Type | CALC, computed and verified in Python |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the algorithm and bus bandwidth of an 8-GPU all-reduce.

## Steps

1. algbw = data size / time. busbw = algbw x 2(n-1)/n for all-reduce.
2. Example: n = 8 GPUs, 1 GiB, finished in 6 ms.
3. Compute busbw in GB/s (1 GiB = 1.073741824 GB).

## Solution

Verified expression: `round(1.073741824/0.006*2*7/8, 1)` = **313.2**

```
algbw = 1.0737 GB / 0.006 s = 178.96 GB/s; busbw = 178.96 x 14/8 = 313.2 GB/s. busbw is compared with the link/NVLink speed to judge efficiency.
```

## Automatic verification

```bash
make curriculum ID=115
```

## Questions and answers

<details><summary>Why use busbw instead of algbw?</summary>

busbw does not depend on the number of ranks, so it can be compared directly with hardware bandwidth.
</details>
