# UC-028: SVI and inter-VLAN routing

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2/3 |
| Source material | Day 4 U9 (SVI) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:12, 12.2 s) |

## Goal

Create a gateway on the switch (SVI) so two VLANs can talk to each other.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1: VLAN 2 (swp8) and VLAN 3 (swp9).
2. `nv set interface vlan2 ip address 172.16.2.1/24` and vlan3 172.16.3.1/24.
3. host1 172.16.2.11 gateway .1; host2 172.16.3.12 gateway .1; ping across VLANs.

## Solution

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 2-3
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv set interface vlan2 ip address 172.16.2.1/24
nv set interface vlan3 ip address 172.16.3.1/24

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 172.16.2.11/24 dev eth2
ip link set eth2 mtu 1500 up
ip route replace 172.16.0.0/16 via 172.16.2.1 dev eth2

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 172.16.3.12/24 dev eth2
ip link set eth2 mtu 1500 up
ip route replace 172.16.0.0/16 via 172.16.3.1 dev eth2
```

## Automatic verification

```bash
make curriculum ID=28
```

Checks:

- inter-VLAN routing through the SVI
- SVI vlan2 holds the gateway

## Questions and answers

<details><summary>What is the difference between an SVI and a routed port?</summary>

An SVI is the L3 interface of a VLAN on a bridge; a routed port is L3 directly on a physical port.
</details>
