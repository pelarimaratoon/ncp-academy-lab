# UC-026: Bond member failover

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U6 (Bonds) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:11, 17.5 s) |

## Goal

Shut one bond link and make sure traffic is not interrupted.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=04b`.
2. Shut swp5 on leaf1: `ip link set swp5 down`.
3. Ping host1-host3 still works over swp6.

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
make curriculum ID=26
```

Checks:

- ping still passes with one link

## Questions and answers

<details><summary>What is the bond bandwidth after one member dies?</summary>

Half, but the connection survives; the layer3+4 hash moves flows to the remaining member.
</details>
