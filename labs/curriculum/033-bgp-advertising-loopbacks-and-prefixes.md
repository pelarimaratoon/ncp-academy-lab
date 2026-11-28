# UC-033: BGP: advertising loopbacks and prefixes

| | |
|---|---|
| Level | 2 - Basic |
| Area | BGP |
| Source material | Day 4 U13 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 16.2 s) |

## Goal

Exchange loopback prefixes between the switches through BGP.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. `vtysh -c 'show ip route bgp'` on leaf1: leaf2's loopback and the spines'.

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
make curriculum ID=33
```

Checks:

- leaf1 knows leaf2's loopback
- leaf1 knows leaf2's host subnet

## Questions and answers

<details><summary>What does the network command do under the address-family?</summary>

It tells BGP to advertise that prefix if it exists in the routing table.
</details>
