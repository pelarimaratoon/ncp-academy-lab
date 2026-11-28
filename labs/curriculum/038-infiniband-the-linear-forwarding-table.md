# UC-038: InfiniBand: the Linear Forwarding Table

| | |
|---|---|
| Level | 2 - Basic |
| Area | InfiniBand |
| Source material | Day 2 U2 (LFT) and hands-on P4 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Read a switch forwarding table: destination LID to exit port.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ibroute 2` (leaf01).
2. Count the destinations per exit port.

## Automatic verification

```bash
make curriculum ID=38
```

Checks:

- the LFT holds about 24 destinations
- HCA destinations are listed

## Questions and answers

<details><summary>Who computes and programs the LFT?</summary>

The Subnet Manager through its routing engine (e.g. ftree, updn).
</details>
