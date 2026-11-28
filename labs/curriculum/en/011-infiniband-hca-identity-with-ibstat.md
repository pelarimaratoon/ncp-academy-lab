# UC-011: InfiniBand: HCA identity with ibstat

| | |
|---|---|
| Level | 1 - Beginner |
| Area | InfiniBand |
| Source material | Day 2 U2 (ibstat), hands-on P1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Read the HCA port status: state, LID, SM LID, GUID.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make ib-up`, `make ib-shell`.
2. `ibstat`: note State, Physical state, Base lid, SM lid.

## Automatic verification

```bash
make curriculum ID=11
```

Checks:

- the port is Active
- LID 5 assigned by the SM
- the SM is at LID 1 (ufm01)

## Questions and answers

<details><summary>Who assigns the LID?</summary>

The Subnet Manager during fabric initialization; the GUID is fixed at the factory.
</details>
