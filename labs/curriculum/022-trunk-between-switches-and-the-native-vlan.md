# UC-022: Trunk between switches and the native VLAN

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U5 (trunk and native VLAN) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:11, 13.3 s) |

## Goal

Carry two VLANs over a single trunk link between the leaves.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1 and leaf2: VLAN 10,20; swp8 access 10, swp9 access 20; swp5 `bridge domain br_default` (trunk).
2. host1 and host3 in VLAN 10 (192.168.10.x); host2 and host4 in VLAN 20 (192.168.20.x).
3. `bridge vlan show dev swp5`: VLAN 10 and 20 tagged, VLAN 1 untagged.

## Solution

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp5 bridge domain br_default
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- leaf2 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp5 bridge domain br_default
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 192.168.10.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host3 (host) ---
ip addr flush dev eth2
ip addr add 192.168.10.3/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 192.168.20.2/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host4 (host) ---
ip addr flush dev eth2
ip addr add 192.168.20.4/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Automatic verification

```bash
make curriculum ID=22
```

Checks:

- swp5 carries VLAN 10 and 20
- VLAN 10 crosses the trunk
- VLAN 20 crosses the trunk

## Questions and answers

<details><summary>What is the native VLAN?</summary>

The VLAN carried untagged on a trunk (VLAN 1 by default on Cumulus).
</details>
