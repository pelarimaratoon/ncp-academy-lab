# UC-062: Policy routing on a multi-NIC GPU server

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | AI fabric |
| Source material | Day 1 U2 (multi-NIC HGX) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:23, 0.1 s) |

## Goal

Understand why a server with 4 NICs needs an `ip rule` per source address.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ip rule` and `ip route show table 101` on gpu1.
2. Without the rules, replies can leave through the wrong NIC.

## Automatic verification

```bash
make curriculum ID=62
```

Checks:

- a rule per NIC1 source
- table 101 default via leaf1

## Questions and answers

<details><summary>Why does a single default route fail on a multi-NIC host?</summary>

Replies use the main table so they can leave through another NIC (asymmetric) and get dropped by rp_filter or end up on the wrong rail.
</details>
