# UC-010: Reading routes: FRR table vs kernel

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Routing |
| Source material | Day 4 U10 (FRR Protocol Stack) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 16.3 s) |

## Goal

Understand that FRR computes routes and installs them into the Linux kernel.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=05`.
2. On leaf1: `vtysh -c 'show ip route 172.16.28.0/24'` (Known via bgp).
3. `ip route show 172.16.28.0/24` (same route in the kernel, IPv6 link-local next hop).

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
make curriculum ID=10
```

Checks:

- FRR knows the BGP route
- the kernel uses an IPv6 link-local next hop

## Questions and answers

<details><summary>Who fills the kernel routing table?</summary>

zebra (part of FRR) installs the best route of each protocol into the kernel over netlink.
</details>
