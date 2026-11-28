# UC-109: DCQCN converges to a fair share (model)

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (RoCE/DCQCN), model |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 0.1 s) |

## Goal

Model 4 RoCE senders using ECN/CNP to share one 100-unit link with high, fair utilization. This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers.

## Prerequisites

- no lab needed (small Python model)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Run `python3 validation/compute.py dcqcn-sim`.
2. Output: util (total rate / capacity), fairness (Jain index), qmax.
3. Read `dcqcn_sim()` to see the alpha/2 rate cut and the recovery.

## Automatic verification

```bash
make curriculum ID=109
```

Checks:

- utilization >= 0.9 and fairness >= 0.9

## Questions and answers

<details><summary>What does the CNP do?</summary>

Congestion Notification Packet: the receiver sends it to the sender after receiving CE packets; the sender cuts its rate by a factor alpha/2.
</details>
