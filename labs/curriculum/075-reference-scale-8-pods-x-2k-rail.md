# UC-075: Reference scale: 8 PODs x 2K rail

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Design |
| Source material | Day 1 U2 (16.384 GPU) |
| Type | CALC, computed and verified in Python |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the total GPU count of the reference scale-out design.

## Steps

1. One 2K rail POD = 2048 GPUs; scale = 8 PODs.

## Solution

Verified expression: `8*2048` = **16384**

```
8 x 2048 = 16,384 GPUs (as in the material: up to 16k GPUs)
```

## Automatic verification

```bash
make curriculum ID=75
```

## Questions and answers

<details><summary>What is an SU?</summary>

Scalable Unit: a repeated block of servers and leaves; one POD consists of 8 SUs.
</details>
