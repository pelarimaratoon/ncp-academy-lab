# UC-039: InfiniBand: ibtracert, rail-local vs cross-rail

| | |
|---|---|
| Level | 2 - Basic |
| Area | InfiniBand |
| Source material | Day 2 hands-on P5 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Trace the path between LIDs and tell a one-leaf path from a path through a spine.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ibtracert 5 12` (same leaf).
2. `ibtracert 5 8` (different rail, through a spine).

## Automatic verification

```bash
make curriculum ID=39
```

Checks:

- the one-leaf path has no spine
- the cross-rail path goes through a spine

## Questions and answers

<details><summary>Why does NCCL like rail-aligned traffic?</summary>

Fewer hops, low latency and no load on the spines.
</details>
