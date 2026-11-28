# UC-021: VLAN access port and isolation

| | |
|---|---|
| Level | 2 - Basic |
| Area | Layer 2 |
| Source material | Day 3 U5 (VLAN-aware bridge) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 24.3 s) |

## Goal

Separate two hosts on one switch with different VLANs, then join them by changing the port VLAN.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. On leaf1: `nv set bridge domain br_default vlan 10,20`; swp8 access 10, swp9 access 20; apply.
2. host1 192.168.5.1/24 and host2 192.168.5.2/24: ping fails (different VLANs).
3. Move swp9 to VLAN 10, apply, wait for STP (~8 seconds): ping works.

## Solution

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 192.168.5.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 192.168.5.2/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Automatic verification

```bash
make curriculum ID=21
```

Checks:

- different VLANs: host1 cannot reach host2
- move swp9 to VLAN 10
- same VLAN: host1 reaches host2

## Questions and answers

<details><summary>What does access port mean?</summary>

A port that carries one VLAN untagged (PVID/untagged) to a host.
</details>
