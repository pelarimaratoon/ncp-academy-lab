# UC-025: LACP bond between the leaves

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U6 (Bonds) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:11, 12.5 s) |

## Goal

Combine two links into one 802.3ad bond and verify LACP negotiation.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=04b`.
2. `cat /proc/net/bonding/bond56`: both slaves up, Partner Mac Address filled in.

## Solution

```bash
# Base configuration: labs/p04b-bond-lacp/solution/<node>.nv (example: leaf1). Apply with: make solve P=04b
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface bond56 bond member swp5-6
nv set interface bond56 bond mode lacp
nv set interface bond56 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
```

## Automatic verification

```bash
make curriculum ID=25
```

Checks:

- two slaves swp5 and swp6
- LACP learned the partner MAC
- traffic crosses the bond

## Questions and answers

<details><summary>Why is LACP safer than static mode?</summary>

The negotiation detects miswiring and partners that do not support it before any traffic is sent.
</details>
