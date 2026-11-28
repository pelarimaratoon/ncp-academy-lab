# UC-024: STP: blocked ports break the loop

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U7 (STP) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:11, 14.6 s) |

## Goal

Prove that a ring L2 topology is safe because some port is blocked.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=03`.
2. Count `state blocking` ports on all switches: `bridge link show`.
3. Ping host1 to host3 still works.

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
make curriculum ID=24
```

Checks:

- at least one port is blocking
- traffic still flows without a broadcast storm

## Questions and answers

<details><summary>What is the risk of an L2 loop without STP?</summary>

A broadcast storm: frames circle forever without a TTL and saturate CPU/links within seconds.
</details>
