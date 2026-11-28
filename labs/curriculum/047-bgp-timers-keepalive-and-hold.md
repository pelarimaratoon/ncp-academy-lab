# UC-047: BGP timers: keepalive and hold

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U12 (timers) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 0.9 s) |

## Goal

Shorten the timers so failures are detected faster.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Set `timers keepalive 1 hold 3` on the neighbor on leaf1 and spine3.
2. `show bgp neighbors swp1` shows a 3-second hold time.

## Solution

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set vrf default router bgp neighbor swp1 timers keepalive 1
nv set vrf default router bgp neighbor swp1 timers hold 3

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32
nv set vrf default router bgp neighbor swp1 timers keepalive 1
nv set vrf default router bgp neighbor swp1 timers hold 3
```

## Automatic verification

```bash
make curriculum ID=47
```

Checks:

- hold timer of 3 seconds is installed

## Questions and answers

<details><summary>What is the risk of timers that are too short?</summary>

Excessive flapping when the CPU is busy; prefer BFD for fast detection and keep BGP timers moderate.
</details>
