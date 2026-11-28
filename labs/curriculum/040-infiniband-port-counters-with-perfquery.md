# UC-040: InfiniBand: port counters with perfquery

| | |
|---|---|
| Level | 2 - Basic |
| Area | InfiniBand |
| Source material | Day 2 hands-on P2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:21, 12.4 s) |

## Goal

Read the error and traffic counters of a port.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `perfquery 2 1`.
2. Look at SymbolErrorCounter, LinkDownedCounter, PortXmitDiscards.

## Automatic verification

```bash
make curriculum ID=40
```

Checks:

- traffic counters are available
- no symbol errors in the healthy state

## Questions and answers

<details><summary>Which counters point to a bad cable?</summary>

SymbolErrorCounter, LinkErrorRecoveryCounter and LinkDownedCounter that keep rising.
</details>
