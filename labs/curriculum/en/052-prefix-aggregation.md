# UC-052: Prefix aggregation

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U12 (aggregation) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:14, 16.3 s) |

## Goal

Summarize leaf2's two host /24s into one /23 to shrink the spine routing table.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. On leaf2: `nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23`.
3. 172.16.28.0/23 appears on spine3.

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

# --- leaf2 ---
nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23
```

## Automatic verification

```bash
make curriculum ID=52
```

Checks:

- spine3 receives the /23 aggregate

## Questions and answers

<details><summary>What is the trade-off of aggregation?</summary>

A smaller routing table, but the failure of specific prefixes is hidden (blackhole when a member dies).
</details>
