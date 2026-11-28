# UC-108: Head-of-line blocking caused by PFC (model)

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (PFC), model |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 0.2 s) |

## Goal

Show that a victim sharing the aggressor's priority is paused too, and that a separate priority saves it. This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers.

## Prerequisites

- no lab needed (small Python model)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `pfc-sim --pfc 1 --same-prio 1`: the victim gets only about 67%.
2. `pfc-sim --pfc 1 --same-prio 0`: victim 100% because only the aggressor's priority is paused.
3. Conclusion: separate traffic classes (priorities) and do not make all traffic lossless.

## Automatic verification

```bash
make curriculum ID=108
```

Checks:

- same priority: victim 50-79%
- different priority: victim 100%

## Questions and answers

<details><summary>How does a PFC storm happen?</summary>

A stuck NIC/switch keeps sending pause so the pause spreads over the whole fabric; the PFC watchdog cuts the stuck priority.
</details>
