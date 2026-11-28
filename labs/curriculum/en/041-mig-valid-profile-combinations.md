# UC-041: MIG: valid profile combinations

| | |
|---|---|
| Level | 2 - Basic |
| Area | MIG |
| Source material | Day 1 U4 (MIG profile) |
| Type | CALC, computed and verified in Python |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the remaining slices after creating 3 instances of 2g.10gb on a 7-slice GPU.

## Steps

1. The GPU is divided into 7 compute slices; a 2g profile uses 2 slices.
2. 3 x 2g = 6 slices, 1 slice left for one 1g.5gb.

## Solution

Verified expression: `7-3*2` = **1**

```
7 - 3x2 = 1 slice left -> add 1x 1g.5gb (profiles as listed by `nvidia-smi mig -lgip`)
```

## Automatic verification

```bash
make curriculum ID=41
```

## Questions and answers

<details><summary>Which command lists the available profiles?</summary>

`sudo nvidia-smi mig -lgip`.
</details>
