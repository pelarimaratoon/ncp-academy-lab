# UC-030: Bridge MAC table

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U5 (bridge) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:12, 14.7 s) |

## Goal

Read the MAC addresses the bridge has learned and the port where each host sits.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=03`, ping host1-host3.
2. `bridge fdb show br br_default` on leaf1: find host1's MAC on swp8.

## Solution

```bash
# Base configuration: labs/p03-vlans-trunking/solution/<node>.nv (example: leaf1). Apply with: make solve P=03
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
```

## Automatic verification

```bash
make curriculum ID=30
```

Checks:

- host1's MAC is learned on swp8 VLAN 2

## Questions and answers

<details><summary>How long does a MAC entry last?</summary>

The aging time (300 seconds by default) when no traffic is seen from that MAC.
</details>
