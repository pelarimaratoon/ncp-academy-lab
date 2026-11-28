# UC-053: Static VXLAN with head-end replication

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | VXLAN |
| Source material | Day 4 U14 (VXLAN) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:15, 23.2 s) |

## Goal

Bridge L2 between the leaves with VXLAN and no EVPN: the VTEP list is written by hand and MACs are learned in the data plane.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Start from the P05 underlay (loopbacks reach each other).
2. Remove L3 on swp8; swp8 access VLAN 10; VLAN 10 -> VNI 10.
3. `nve vxlan source address <loopback>`, `nve vxlan mac-learning on`, `flooding head-end-replication <peer loopback>`.
4. host1 and host3 in one subnet 10.10.10.0/24: ping.

## Solution

```bash
# Base configuration: labs/p05-bgp-unnumbered/solution/<node>.nv (example: leaf1). Apply with: make solve P=05
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 172.16.18.1/24
nv set interface swp9 ip address 172.16.19.1/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.18.0/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.19.0/24

# --- leaf1 ---
nv unset interface swp8
nv unset interface swp9
nv set interface swp8 bridge domain br_default access 10
nv set bridge domain br_default vlan 10
nv set nve vxlan source address 172.16.100.1
nv set nve vxlan mac-learning on
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.2

# --- leaf2 ---
nv unset interface swp8
nv unset interface swp9
nv set interface swp8 bridge domain br_default access 10
nv set bridge domain br_default vlan 10
nv set nve vxlan source address 172.16.100.2
nv set nve vxlan mac-learning on
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.1

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 10.10.10.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host3 (host) ---
ip addr flush dev eth2
ip addr add 10.10.10.3/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Automatic verification

```bash
make curriculum ID=53
```

Checks:

- ping across static VXLAN
- flood entry to leaf2's VTEP

## Questions and answers

<details><summary>What is the weakness of static VXLAN?</summary>

A manual VTEP list (does not scale) and flood-and-learn; EVPN replaces it with a BGP control plane.
</details>
