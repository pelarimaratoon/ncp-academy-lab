# UC-048: BFD: fast link failure detection

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U12 (BFD) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:14, 7.0 s) |

## Goal

Enable BFD on the BGP session and see the BFD session come up.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `nv set vrf default router bgp neighbor swp1 bfd enable on` on both sides.
2. `vtysh -c 'show bfd peers brief'`: status up.

## Solution

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set vrf default router bgp neighbor swp1 bfd enable on

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32
nv set vrf default router bgp neighbor swp1 bfd enable on
```

## Automatic verification

```bash
make curriculum ID=48
```

Checks:

- BFD session is up

## Questions and answers

<details><summary>Why is BFD used together with BGP in an AI fabric?</summary>

The 9-second BGP hold time is too long for training; BFD detects a failure in hundreds of milliseconds and triggers route withdrawal.
</details>
