# UC-114: All-reduce survives an uplink failure

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Distributed compute |
| Source material | Day 4 (BGP ECMP), UC1 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:48, 35.4 s) |

## Goal

Bring down one leaf1 uplink and confirm the all-reduce still completes correctly over the other ECMP path.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. The BGP unnumbered fabric is up (`make solve P=05`).
2. Run `python3 validation/compute.py allreduce --mb 4 --down leaf1:swp1` (swp1 is shut down, then waits 8 seconds).
3. BGP withdraws the swp1 path; traffic uses swp2 and the result stays correct.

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
make curriculum ID=114
```

Checks:

- all-reduce completes correctly while leaf1:swp1 is down

## Questions and answers

<details><summary>Why can a real NCCL job still fail?</summary>

BGP convergence/timers can be slower than the NCCL timeout; that is why BFD and fast timers matter (UC-048).
</details>
