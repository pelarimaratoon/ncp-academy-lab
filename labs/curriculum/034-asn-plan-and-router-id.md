# UC-034: ASN plan and router-id

| | |
|---|---|
| Level | 2 - Basic |
| Area | BGP |
| Source material | Day 4 U12 (BGP in the Data Center) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 16.4 s) |

## Goal

Verify the ASN plan: spines share an ASN, every leaf has its own.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. `show bgp summary` on leaf1 (AS 65101) and spine3 (AS 65100).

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
make curriculum ID=34
```

Checks:

- leaf1 AS 65101
- spine3 AS 65100
- router-id = loopback

## Questions and answers

<details><summary>Why must leaf ASNs be unique in an eBGP-everywhere design?</summary>

So AS-path loop prevention does not drop routes between leaves and the peering stays external.
</details>
