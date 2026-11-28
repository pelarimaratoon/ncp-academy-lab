# UC-004: Port admin up/down and LLDP neighbors

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 3 U4 (Interface), Day 3 U2 (LLDP) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 6.4 s) |

## Goal

Enable ports, view LLDP neighbors and shut a port administratively.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Start from the practice 01 state (`make solve P=01`).
2. `lldpctl | head -30` on leaf1: find SysName spine3 and spine4.
3. `nv set interface swp5 link state down; nv config apply`, then `ip -br link show swp5`.

## Solution

```bash
# Base configuration: labs/p01-first-steps/solution/<node>.nv (example: leaf1). Apply with: make solve P=01
nv set system hostname leaf1
nv set interface swp1,swp2,swp5,swp6,swp8,swp9
```

## Automatic verification

```bash
make curriculum ID=4
```

Checks:

- LLDP sees spine3 on leaf1
- swp5 is admin down

## Questions and answers

<details><summary>Why is LLDP useful before any L3 configuration?</summary>

It verifies that the physical cabling matches the plan (who is the neighbor on which port) before you blame a protocol.
</details>
