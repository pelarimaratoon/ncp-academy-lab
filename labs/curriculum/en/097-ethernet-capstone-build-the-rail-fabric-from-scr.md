# UC-097: Ethernet capstone: build the rail fabric from scratch until verification passes

| | |
|---|---|
| Level | 5 - Expert |
| Area | Capstone |
| Source material | All Day 3-4, Day 1 U2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 90 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:24, 23.7 s) |

## Goal

Build a rail-optimized underlay to spec (BGP unnumbered + BFD, 4 rails, 2 spines) and pass every automatic check.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Read the spec in `labs/uc1-rail-fabric/README.md` (addresses 10.<rail>.<server>.0/31, spine ASN 65000, leaf 65001-65004).
2. Deploy the skeleton: `make uc UC=1 A=up` (the solution is included; to practise, empty `labs/uc1-rail-fabric/solution/*.nv` and write your own with `nvl load`).
3. Run `make verify P=uc1`: 11 checks including a measured failover.
4. Add one server and one new rail through the UI (`make ui`) and verify.

## Automatic verification

```bash
make curriculum ID=97
```

Checks:

- the 11 capstone checks pass

## Questions and answers

<details><summary>What shows your design is really ready?</summary>

Every automatic check is green including the failure test (failover) and the negative tests, not just a ping that succeeds.
</details>
