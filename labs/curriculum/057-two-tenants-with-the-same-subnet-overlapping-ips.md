# UC-057: Two tenants with the same subnet (overlapping IPs)

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | Multi-tenant |
| Source material | Day 1 U2 (multi-tenancy), Day 4 U15 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:16, 30.6 s) |

## Goal

Separate two tenants with different VNIs even though both use 192.168.1.0/24.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make uc UC=2 A=up` (or run the verification below).
2. host1/host3 = tenant A (VNI 5100), host2/host4 = tenant B (VNI 5200).
3. host1 cannot reach host4 although they share a subnet.

## Solution

```bash
# Base configuration: labs/uc2-tenancy/solution/<node>.nv (example: leaf1). Apply with: make uc UC=2 A=up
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
nv set interface swp8 bridge domain br_default access 100
nv set interface swp9 bridge domain br_default access 200
nv set bridge domain br_default vlan 100,200
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 100 vni 5100
nv set bridge domain br_default vlan 200 vni 5200
```

## Automatic verification

```bash
make curriculum ID=57
```

Checks:

- tenant A reaches itself
- tenant B reaches itself
- isolation between tenants

## Questions and answers

<details><summary>Why does ARP not leak between tenants?</summary>

Broadcast is limited to the VNI domain; a different VNI means a different L2 domain.
</details>
