# UC-037: InfiniBand: the master subnet manager

| | |
|---|---|
| Level | 2 - Basic |
| Area | InfiniBand |
| Source material | Day 2 U2 dan hands-on P4 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Identify the master SM, its LID and its state.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `sminfo`.
2. Match the SM LID with the ibstat result.

## Automatic verification

```bash
make curriculum ID=37
```

Checks:

- the SM is MASTER
- the SM is at LID 1

## Questions and answers

<details><summary>How many master SMs per subnet?</summary>

Only one; other SMs are standby and take over if the master fails.
</details>
