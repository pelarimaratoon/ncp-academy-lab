# UC-032: BGP unnumbered: the first session

| | |
|---|---|
| Level | 2 - Basic |
| Area | BGP |
| Source material | Day 4 U13 (BGP Unnumbered) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 4.0 s) |

## Goal

Form an eBGP session between leaf1 and spine3 without IP addresses on the link.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1 ASN 65101, spine3 ASN 65100, neighbor swp1 remote-as external.
2. `vtysh -c 'show bgp summary'`: the peer is Established.

## Solution

```bash
# --- leaf1 ---
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external

# --- spine3 ---
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
```

## Automatic verification

```bash
make curriculum ID=32
```

Checks:

- session Established

## Questions and answers

<details><summary>Where does the next hop address come from?</summary>

The neighbor's IPv6 link-local address learned through neighbor discovery (RFC 5549).
</details>
