# UC-107: PFC: lossless vs lossy (model)

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (PFC), model |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 0.2 s) |

## Goal

Show that PFC turns buffer overflow into pause so no packet is dropped. This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers.

## Prerequisites

- no lab needed (small Python model)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Run `python3 validation/compute.py pfc-sim --pfc 0`: a 150% incast produces thousands of drops.
2. Run `--pfc 1`: 0 drops and pause events (XOFF/XON).
3. Change the XOFF/XON thresholds in `pfc_sim()` to see the effect.

## Automatic verification

```bash
make curriculum ID=107
```

Checks:

- without PFC: buffer overflow, drops > 0
- with PFC: 0 drops, pause events present

## Questions and answers

<details><summary>What is the risk of PFC?</summary>

Pause spreads backwards (head-of-line blocking, PFC storm, deadlock); hence the watchdog and ECN so that pauses are rare.
</details>
