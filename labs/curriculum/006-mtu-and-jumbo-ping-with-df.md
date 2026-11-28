# UC-006: MTU and jumbo ping with DF

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 3 U4 (link mtu) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 2.3 s) |

## Goal

Prove the MTU limit with a don't-fragment ping.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=02` (swp1 has MTU 9000).
2. `ping -M do -s 8972 172.16.13.3` succeeds.
3. `ping -M do -s 8973 172.16.13.3` fails (message too long).

## Solution

```bash
# Base configuration: labs/p02-basic-switch/solution/<node>.nv (example: leaf1). Apply with: make solve P=02
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1 ip address 172.16.13.1/24
nv set interface swp2 ip address 172.16.14.1/24
nv set interface swp1 link mtu 9000
```

## Automatic verification

```bash
make curriculum ID=6
```

Checks:

- 8972+28=9000 bytes pass
- 8973 exceeds MTU 9000 and is rejected

## Questions and answers

<details><summary>Where does the 28 come from?</summary>

20 bytes of IP header + 8 bytes of ICMP header; ping payload + 28 = IP packet size.
</details>
