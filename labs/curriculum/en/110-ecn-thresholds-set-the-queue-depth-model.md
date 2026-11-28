# UC-110: ECN thresholds set the queue depth (model)

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (RoCE/DCQCN), tuning |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 0.3 s) |

## Goal

Prove that a low Kmax keeps the queue short under DCQCN. This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers.

## Prerequisites

- no lab needed (small Python model)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `dcqcn-sim --kmin 5 --kmax 15` and `dcqcn-sim --kmin 60 --kmax 200`.
2. Compare qmax: low thresholds give a much smaller maximum queue.
3. Utilization stays high in both.

## Automatic verification

```bash
make curriculum ID=110
```

Checks:

- low thresholds: smaller maximum queue

## Questions and answers

<details><summary>Why does a short queue matter for AI?</summary>

Tail latency slows every collective iteration; one slow link holds back the whole job.
</details>
