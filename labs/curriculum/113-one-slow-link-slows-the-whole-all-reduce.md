# UC-113: One slow link slows the whole all-reduce

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Distributed compute |
| Source material | Day 1 U2 (collective), performa |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:47, 29.9 s) |

## Goal

Limit every host to 30 Mbit and watch the busbw of the whole job collapse (straggler).

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Run a healthy all-reduce: `python3 validation/compute.py allreduce --mb 4` (hundreds of Mbit).
2. Run with a limit: `--rate 30` caps every host's eth2 at 30 Mbit (tbf).
3. Compare busbw: the job runs at the speed of the slowest link.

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
make curriculum ID=113
```

Checks:

- healthy busbw >= 5x limited busbw

## Questions and answers

<details><summary>Why does one slow link affect everyone?</summary>

Collectives are synchronous: every step waits for the slowest rank, so the whole job moves at the worst link.
</details>
