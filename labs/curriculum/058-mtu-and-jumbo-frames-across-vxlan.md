# UC-058: MTU and jumbo frames across VXLAN

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | VXLAN |
| Source material | Day 4 U14 (overhead VXLAN) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:17, 22.7 s) |

## Goal

Prove that a 9000-byte jumbo ping passes through the overlay (50 bytes of overhead).

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`; set the host MTU to 9000.
2. `ping -M do -s 8972 172.16.10.28` from host1.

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

# --- host1 (host) ---
ip link set eth2 mtu 9000

# --- host3 (host) ---
ip link set eth2 mtu 9000
```

## Automatic verification

```bash
make curriculum ID=58
```

Checks:

- a 9000-byte packet passes through VXLAN
- vxlan10 MTU = 9166 (9216 - 50)

## Questions and answers

<details><summary>Where does 9166 come from?</summary>

The 9216 underlay MTU minus the 50 bytes of VXLAN overhead (outer IP 20 + UDP 8 + VXLAN 8 + inner Ethernet 14).
</details>
