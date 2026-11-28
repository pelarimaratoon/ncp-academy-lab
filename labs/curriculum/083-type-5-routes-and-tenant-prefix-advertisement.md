# UC-083: Type-5 routes and tenant prefix advertisement

| | |
|---|---|
| Level | 4 - Advanced |
| Area | EVPN |
| Source material | Day 4 U16 |
| Type | RUN-VRF, needs a kernel with VRF (OrbStack/Colima) |
| Estimated time | 40 min |
| Test status | skipped: needs a kernel with VRF (not Docker Desktop) |

## Goal

Advertise tenant prefixes (not only host /32s) through EVPN Type-5.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Start from P07; add `redistribute connected` to the VRF NVIDIA.
2. `show bgp l2vpn evpn route type prefix`.

## Solution

```bash
# Base configuration: labs/p07-symmetric-routing/solution/<node>.nv (example: leaf1). Apply with: make solve P=07
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set router vrr enable on
nv set interface vlan10 ip address 172.16.10.252/24
nv set interface vlan10 ip vrr address 172.16.10.254/24
nv set interface vlan10 ip vrr mac-address 00:00:00:00:00:0A
nv set interface vlan10 ip vrr state up
nv set interface vlan10 ip vrf NVIDIA
nv set vrf NVIDIA evpn vni 4001

# --- leaf1 ---
nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on

# --- leaf2 ---
nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on
```

## Automatic verification

```bash
make curriculum ID=83
```

Checks:

- Type-5 routes are shown

## Questions and answers

<details><summary>When is Type-5 needed?</summary>

For subnets behind a router/VRF or an external default route, which are not learned through MAC/IP Type-2.
</details>
