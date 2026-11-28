# UC-063: ECMP polarization with elephant flows

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | AI fabric |
| Source material | Day 1 U2 (ECMP), AI lab |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:18, 45.4 s) |

## Goal

Measure the distribution of 16 flows between two servers with L3 vs L4 hashing.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. `python3 validation/usecases.py uc3-ecmp`.
3. L3 hash: one uplink carries almost 100%; L4 hash: the flows spread.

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
make curriculum ID=63
```

Checks:

- the L3 hash polarizes
- the L4 hash distributes

## Questions and answers

<details><summary>How do vendors fight polarization?</summary>

Flowlet/dynamic load balancing, adaptive routing or packet spraying in silicon.
</details>
