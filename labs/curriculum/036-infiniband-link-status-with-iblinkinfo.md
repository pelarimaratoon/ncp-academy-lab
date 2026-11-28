# UC-036: InfiniBand: link status with iblinkinfo

| | |
|---|---|
| Level | 2 - Basic |
| Area | InfiniBand |
| Source material | Day 2 hands-on P2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Read the physical and logical status of every fabric link.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `iblinkinfo | head -20`.
2. Count the Active links.

## Automatic verification

```bash
make curriculum ID=36
```

Checks:

- dozens of Active links
- physical state LinkUp

## Questions and answers

<details><summary>What does Active/LinkUp mean?</summary>

Logical state Active (the SM has configured the port) and physical state LinkUp (normal signal).
</details>
