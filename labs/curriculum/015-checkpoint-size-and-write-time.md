# UC-015: Checkpoint size and write time

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Storage |
| Source material | Day 1 U3 (training workflow) |
| Type | CALC, computed and verified in Python |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Estimate the checkpoint size of a 70-billion-parameter model and the time to write it to 20 GB/s storage.

## Steps

1. Common assumption: bf16 weights 2 B + fp32 master weights 4 B + Adam optimizer (m, v in fp32) 8 B = 14 B per parameter.
2. Size = parameters x 14 bytes; time = size / throughput.

## Solution

Verified expression: `70e9*14/1e9` = **980**

```
size = 70e9 x 14 B = 980 GB; time at 20 GB/s = 980/20 = 49 seconds
```

## Automatic verification

```bash
make curriculum ID=15
```

## Questions and answers

<details><summary>Why are checkpoints often written by rank 0 or split per rank?</summary>

Writing from one rank loads a single path; splitting per rank uses the parallel bandwidth of the storage.
</details>
