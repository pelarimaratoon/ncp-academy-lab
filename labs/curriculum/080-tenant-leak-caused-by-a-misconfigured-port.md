# UC-080: Tenant leak caused by a misconfigured port

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Multi-tenant |
| Source material | UC2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:18, 27.6 s) |

## Goal

Show that one port in the wrong VLAN breaks tenant isolation.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Start from UC2 (`make uc UC=2 A=up`).
2. On leaf2 move swp9 (tenant B) to VLAN 100 (tenant A).
3. host1 can now reach host4.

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
make curriculum ID=80
```

Checks:

- the tenant isolation leaks

## Questions and answers

<details><summary>How do you prevent it?</summary>

A single source of truth (IaC), automatic validation after changes, and auditing port configuration against the tenant inventory.
</details>
