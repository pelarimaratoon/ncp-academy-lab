# UC-082: Symmetric routing: VRF and L3 VNI

| | |
|---|---|
| Level | 4 - Advanced |
| Area | EVPN |
| Source material | Day 4 U16-U17 |
| Type | RUN-VRF, needs a kernel with VRF (OrbStack/Colima) |
| Estimated time | 40 min |
| Test status | skipped: needs a kernel with VRF (not Docker Desktop) |

## Goal

Distributed inter-subnet routing with an anycast gateway and one transit VNI per tenant.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=07` (needs a kernel with VRF).
2. host1 -> host4 through the two VRR gateways.
3. `show evpn vni`: VNI 4001 of type L3.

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

# --- host4 (host) ---
ping -c 1 -W 2 172.16.20.254 >/dev/null 2>&1
true

# --- host1 (host) ---
ping -c 1 -W 2 172.16.10.254 >/dev/null 2>&1
true
```

## Automatic verification

```bash
make curriculum ID=82
```

Checks:

- L3 VNI 4001
- symmetric routing host1 -> host4

## Questions and answers

<details><summary>What is the difference between symmetric and asymmetric?</summary>

Symmetric: both ingress and egress route through the L3 VNI so leaves do not need every subnet; asymmetric: only the ingress routes.
</details>
