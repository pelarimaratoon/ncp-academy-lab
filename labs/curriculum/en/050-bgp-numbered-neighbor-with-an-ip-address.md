# UC-050: BGP numbered neighbor with an IP address

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U11 (BGP Overview) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:14, 4.0 s) |

## Goal

Form a classic eBGP session with /30 addresses and compare it with unnumbered.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1 swp1 10.1.3.1/30, spine3 swp1 10.1.3.2/30.
2. `neighbor 10.1.3.2 remote-as 65100` (leaf1) and `neighbor 10.1.3.1 remote-as 65101` (spine3).

## Solution

```bash
# --- leaf1 ---
nv set interface swp1 ip address 10.1.3.1/30
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor 10.1.3.2 remote-as 65100

# --- spine3 ---
nv set interface swp1 ip address 10.1.3.2/30
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor 10.1.3.1 remote-as 65101
```

## Automatic verification

```bash
make curriculum ID=50
```

Checks:

- peer 10.1.3.2 AS 65100
- session Established

## Questions and answers

<details><summary>What is the advantage of unnumbered over numbered?</summary>

No link addresses to plan, exhaust or mistype; suits large fabrics.
</details>
