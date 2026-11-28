# UC-056: EVPN route types: Type-2 and Type-3

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | EVPN |
| Source material | Day 4 U15 (route type) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:16, 24.6 s) |

## Goal

Recognize MAC/IP routes (Type-2) and inclusive multicast routes (Type-3).

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`, ping between hosts.
2. `show bgp l2vpn evpn route type macip` (Type-2).
3. `... type multicast` (Type-3).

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
make curriculum ID=56
```

Checks:

- Type-2 route (MAC/IP)
- Type-3 route (flood list)

## Questions and answers

<details><summary>What does Type-3 do?</summary>

It announces the VTEPs taking part in a VNI so BUM flooding is only sent to the relevant VTEPs (head-end replication).
</details>
