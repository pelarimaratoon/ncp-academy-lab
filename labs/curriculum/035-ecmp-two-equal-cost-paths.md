# UC-035: ECMP: two equal-cost paths

| | |
|---|---|
| Level | 2 - Basic |
| Area | BGP |
| Source material | Day 4 U12 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 16.2 s) |

## Goal

See the route to a remote subnet use both spines.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. `show ip route 172.16.28.0/24`: two link-local next hops.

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
```

## Automatic verification

```bash
make curriculum ID=35
```

Checks:

- two next hops through swp1 and swp2

## Questions and answers

<details><summary>What makes ECMP work between different ASNs?</summary>

maximum-paths and multipath-relax in BGP; nv-lite renders them automatically.
</details>
