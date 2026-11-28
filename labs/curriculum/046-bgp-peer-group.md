# UC-046: BGP peer-group

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | BGP |
| Source material | Day 4 U12 (peer-group) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 1.0 s) |

## Goal

Group identical neighbor configuration into one peer-group (scales to many spines).

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. On leaf1 create `peer-group SPINE remote-as external`.
2. Attach swp1 and swp2 to the group: `neighbor swp1 peer-group SPINE`.
3. Check the sessions and `show running-config | include peer-group`.

## Solution

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp peer-group SPINE remote-as external
nv set vrf default router bgp neighbor swp1 peer-group SPINE
nv set vrf default router bgp neighbor swp2 peer-group SPINE

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32

# --- spine4 ---
nv set interface lo ip address 172.16.100.4/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.4
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.4/32
```

## Automatic verification

```bash
make curriculum ID=46
```

Checks:

- two sessions Established through the peer-group
- the configuration uses the peer-group

## Questions and answers

<details><summary>What is the benefit of a peer-group?</summary>

One place to change policy/timers for all similar neighbors; fewer configuration mistakes and less update load.
</details>
