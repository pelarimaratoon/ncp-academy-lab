# UC-029: VRR: virtual gateway with a shared MAC

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2/3 |
| Source material | Day 4 U9 (VRR) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:12, 13.3 s) |

## Goal

Make sure the host receives the same virtual MAC for the anycast gateway.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=04`.
2. From host1: `ping 172.16.2.254`, then `ip neigh show 172.16.2.254`.
3. The MAC must be 00:00:5e:00:01:02.

## Solution

```bash
# Base configuration: labs/p04-vrr/solution/<node>.nv (example: leaf1). Apply with: make solve P=04
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv set router vrr enable on
nv set interface vlan2 ip address 172.16.2.252/24
nv set interface vlan2 ip vrr address 172.16.2.254/24
nv set interface vlan2 ip vrr mac-address 00:00:5e:00:01:02
nv set interface vlan2 ip vrr state up
nv set interface vlan3 ip address 172.16.3.252/24
nv set interface vlan3 ip vrr address 172.16.3.254/24
nv set interface vlan3 ip vrr mac-address 00:00:5e:00:01:03
nv set interface vlan3 ip vrr state up
```

## Automatic verification

```bash
make curriculum ID=29
```

Checks:

- gateway MAC = VRR MAC

## Questions and answers

<details><summary>Why does the VRR gateway survive when one leaf dies?</summary>

Both leaves hold the same virtual IP and MAC; the host sees no difference as long as it is attached to a live leaf.
</details>
