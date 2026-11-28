# UC-012: InfiniBand: inventory with ibhosts and ibswitches

| | |
|---|---|
| Level | 1 - Beginner |
| Area | InfiniBand |
| Source material | Day 2 hands-on P1-P2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

List every HCA and switch in the subnet.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ibhosts`, `ibswitches`.
2. Count them (17 HCAs including ufm01, 6 switches).

## Automatic verification

```bash
make curriculum ID=12
```

Checks:

- 17 channel adapters
- 6 switches (4 leaf, 2 spine)

## Questions and answers

<details><summary>Why 4 HCAs per server?</summary>

Rail-optimized: each GPU/HCA connects to a different rail leaf.
</details>
