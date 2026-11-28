# UC-066: InfiniBand: finding a problem port from counters

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | InfiniBand |
| Source material | Day 2 U3 (ibdiagnet counters) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:22, 13.4 s) |

## Goal

Inject errors on one port and detect them with perfquery.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `docker exec ncp-ibsim ibsim-cmd PerformanceSet '"leaf01"[1]' PortCounters.SymbolErrorCounter=900`.
2. `perfquery 2 1`: SymbolErrorCounter 900.

## Automatic verification

```bash
make curriculum ID=66
```

Checks:

- the error counter is visible
- other ports are clean

## Questions and answers

<details><summary>What is the field action?</summary>

Clear the counters (`ibdiagnet -pc`), wait and see whether they rise again; reseat/replace the cable or transceiver and repeat.
</details>
