# UC-049: Redistribute connected

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U12 (redistribute) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:14, 4.0 s) |

## Goal

Advertise every connected subnet without writing each network by hand.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1 swp8 10.8.8.1/24.
2. `nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on`.
3. On spine3: the prefix 10.8.8.0/24 learned through BGP.

## Solution

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 10.8.8.1/24
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32
```

## Automatic verification

```bash
make curriculum ID=49
```

Checks:

- spine3 learns 10.8.8.0/24

## Questions and answers

<details><summary>What is the risk of redistribute connected?</summary>

Every connected interface (including management) leaks into the fabric; in production use a route-map/filter.
</details>
