# UC-027: Misconfiguration: LACP on one side, static on the other

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U6 (mode bond) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:12, 19.6 s) |

## Goal

See the symptom of a bond mode mismatch: the LACP partner is never filled in.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=04b`.
2. On leaf2: `nv set interface bond56 bond mode static; nv config apply`.
3. On leaf1: Partner Mac Address becomes 00:00:00:00:00:00.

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
make curriculum ID=27
```

Checks:

- leaf1 does not get an LACP partner

## Questions and answers

<details><summary>How do you diagnose it in the field?</summary>

Check Partner Mac and Aggregator ID in /proc/net/bonding; LACP active on one side with no reply means the peer does not speak LACP.
</details>
