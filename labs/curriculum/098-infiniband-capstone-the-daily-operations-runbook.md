# UC-098: InfiniBand capstone: the daily operations runbook

| | |
|---|---|
| Level | 5 - Expert |
| Area | Capstone |
| Source material | Day 2 all |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 60 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:23, 29.0 s) |

## Goal

Run the daily fabric checks (SM, inventory, links, paths, counters) and the failure scenario until recovery.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Daily checks: sminfo, ibswitches/ibhosts, iblinkinfo, perfquery.
2. Scenario: cut a link, detect it, recover (UC4).
3. Run `make verify P=ib` and `make verify P=uc4`.

## Automatic verification

```bash
make curriculum ID=98
```

Checks:

- the daily fabric checks pass
- the failure and recovery scenario passes

## Questions and answers

<details><summary>What must be in a real runbook but cannot be simulated here?</summary>

Scheduled ibdiagnet, firmware checks, BER tests, UFM health/topology compare and physical cable handling.
</details>
