# UC-077: Single spine failure and blast radius

| | |
|---|---|
| Level | 4 - Advanced |
| Area | AI fabric |
| Source material | UC1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:24, 10.4 s) |

## Goal

Shut all ports of spine1 and make sure every rail stays connected through spine2.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. On spine1: `ip link set swp1..4 down`.
2. Cross-rail ping still works.
3. Leaf1 now has a single next hop.

## Automatic verification

```bash
make curriculum ID=77
```

Checks:

- cross-rail stays alive
- the next hop through spine1 (swp9) is gone from the kernel table

## Questions and answers

<details><summary>How much cross-rail capacity is left?</summary>

Half (one of two spines); that is why the design keeps 1:1 oversubscription when healthy and monitors headroom.
</details>
