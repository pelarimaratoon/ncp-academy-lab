# UC-016: MIG: maximum GPU instances per system

| | |
|---|---|
| Level | 1 - Beginner |
| Area | MIG |
| Source material | Day 1 U4 (MIG) |
| Type | CALC, computed and verified in Python |
| Estimated time | 5 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the GPU instance limit of an 8-GPU system.

## Steps

1. MIG supports up to 7 GPU instances per GPU.
2. 8 GPUs x 7 instances.

## Solution

Verified expression: `8*7` = **56**

```
8 x 7 = 56 GPU instances (as in the material: up to 56 GIs on DGX A100/H100)
```

## Automatic verification

```bash
make curriculum ID=16
```

## Questions and answers

<details><summary>What isolation does MIG give?</summary>

Every GI has its own compute and memory allocation so different jobs do not disturb each other.
</details>
