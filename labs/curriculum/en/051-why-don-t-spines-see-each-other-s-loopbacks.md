# UC-051: Why don't spines see each other's loopbacks?

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 lab guide P5 (advanced question) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:14, 16.3 s) |

## Goal

Understand AS-path loop prevention in a design where the spines share an ASN.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. On spine3: `show ip route 172.16.100.4/32` (not present).
3. From leaf1 both spine loopbacks are visible.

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
make curriculum ID=51
```

Checks:

- spine3 has no route to spine4's loopback
- leaf1 has a route to spine4

## Questions and answers

<details><summary>How can the spines see each other?</summary>

Different ASNs per spine or `allowas-in`; usually unnecessary because the spines only transit.
</details>
