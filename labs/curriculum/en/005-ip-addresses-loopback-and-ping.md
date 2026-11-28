# UC-005: IP addresses, loopback and ping

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 3 U4 (Interface Configuration) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 2.2 s) |

## Goal

Give addresses to the loopback and routed links, then test with ping.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=02`.
2. On leaf1: `ip -br addr` (lo 172.16.100.1/32, swp1 172.16.13.1/24).
3. `ping -c2 172.16.13.3` to spine3.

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
make curriculum ID=5
```

Checks:

- the loopback is configured
- leaf1 reaches spine3

## Questions and answers

<details><summary>Why does the loopback use /32?</summary>

A single stable host address for the router-id and VTEP source that does not depend on the state of one link.
</details>
