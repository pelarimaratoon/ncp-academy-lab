# UC-055: Different VLANs per leaf, same VNI

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | EVPN |
| Source material | Day 4 lab guide P6 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:15, 21.5 s) |

## Goal

Show that VLANs are local and the VNI is global.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`.
2. leaf1: VNI 10 = VLAN 10; leaf2: VNI 10 = VLAN 100.
3. Compare `bridge vlan show dev vxlan10` on both leaves (the PVID VLAN on the VXLAN port).

## Solution

```bash
# Base configuration: labs/p06-vxlan-evpn/solution/<node>.nv (example: leaf1). Apply with: make solve P=06
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
```

## Automatic verification

```bash
make curriculum ID=55
```

Checks:

- leaf1: vxlan10 (VNI 10) maps VLAN 10
- leaf2: vxlan10 (VNI 10) maps VLAN 100

## Questions and answers

<details><summary>Why is this useful in operations?</summary>

Every rack/leaf can use its own VLAN IDs without clashes; only the VNI has to be consistent.
</details>
