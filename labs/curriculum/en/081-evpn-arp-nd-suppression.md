# UC-081: EVPN ARP/ND suppression

| | |
|---|---|
| Level | 4 - Advanced |
| Area | EVPN |
| Source material | Day 4 U15 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:19, 22.7 s) |

## Goal

Reduce ARP flooding in the overlay with suppression on the VTEP.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`, then `nv set nve vxlan arp-nd-suppress on` on both leaves.
2. `bridge -d link show dev vxlan10`: neigh_suppress on.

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

# --- leaf1 ---
nv set nve vxlan arp-nd-suppress on

# --- leaf2 ---
nv set nve vxlan arp-nd-suppress on
```

## Automatic verification

```bash
make curriculum ID=81
```

Checks:

- neigh_suppress is active on vxlan10
- connectivity stays normal

## Questions and answers

<details><summary>How does suppression work?</summary>

The VTEP answers ARP from the neighbor table built from EVPN Type-2 so requests are not flooded to every VTEP.
</details>
