# UC-065: InfiniBand: the updn routing engine

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | InfiniBand |
| Source material | Day 2 U2 (routing engine) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:21, 12.4 s) |

## Goal

Run OpenSM with the Up/Down routing engine and make sure the LFT is programmed.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Restart the simulator: `docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`.
2. Check the OpenSM log and `ibroute 2`.

## Automatic verification

```bash
make curriculum ID=65
```

Checks:

- OpenSM runs with the updn routing engine
- SM master
- LFT programmed

## Questions and answers

<details><summary>When to choose ftree vs updn?</summary>

ftree for a regular fat tree (better performance); updn is general-purpose for irregular topologies and deadlock-free.
</details>
