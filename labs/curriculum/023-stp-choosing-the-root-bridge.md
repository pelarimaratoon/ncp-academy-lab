# UC-023: STP: choosing the root bridge

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U7 (STP) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:11, 11.3 s) |

## Goal

Make spine3 the root bridge with a low priority.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=03` (spine3 priority 4096).
2. On spine3: compare `root_id` and `bridge_id` in `/sys/class/net/br_default/bridge/`.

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
make curriculum ID=23
```

Checks:

- spine3 is the root bridge

## Questions and answers

<details><summary>How is the root chosen?</summary>

The lowest Bridge ID wins (priority, then MAC); priority is set in multiples of 4096.
</details>
