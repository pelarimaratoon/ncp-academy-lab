# UC-054: EVPN L2 VNI end to end

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | EVPN |
| Source material | Day 4 U15 (EVPN) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:15, 22.5 s) |

## Goal

Build an L2 overlay with EVPN and inspect the VNIs and remote VTEPs.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`.
2. `show evpn vni` on leaf1: VNI 10 and 20 with one remote VTEP.
3. Ping host1-host3.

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
make curriculum ID=54
```

Checks:

- VNI 10 L2 exists
- VNI 20 L2 exists
- host1 to host3 over VNI 10

## Questions and answers

<details><summary>What is the difference from static VXLAN?</summary>

VTEPs and MACs are advertised through BGP EVPN (Type-3/Type-2); there is no manual list and flooding is limited.
</details>
