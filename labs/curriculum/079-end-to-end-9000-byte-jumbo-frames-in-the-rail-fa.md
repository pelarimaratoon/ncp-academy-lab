# UC-079: End-to-end 9000-byte jumbo frames in the rail fabric

| | |
|---|---|
| Level | 4 - Advanced |
| Area | AI fabric |
| Source material | Day 5 Performance (MTU) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:24, 7.4 s) |

## Goal

Prove that MTU 9000 is consistent from the server across the leaf and the spine.

## Prerequisites

- `make uc UC=1 A=up` (rail-optimized fabric running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ip route flush cache` (drop the PMTU cached from earlier tests).
2. `ping -M do -s 8972 -I 10.1.1.1 10.2.2.1`.
3. `-s 8973` fails at the source (above MTU 9000).

## Automatic verification

```bash
make curriculum ID=79
```

Checks:

- 9000 bytes pass cross-rail
- 9001 bytes are rejected

## Questions and answers

<details><summary>What is the PMTU cache?</summary>

The kernel stores the path MTU learned from an ICMP 'fragmentation needed' for several minutes; after the MTU is fixed, `ip route flush cache` makes sure the old value is gone.
</details>

<details><summary>Why must the MTU be consistent end to end?</summary>

One hop with a small MTU drops DF packets or forces PMTUD and fragmentation that ruins RDMA/TCP performance.
</details>
