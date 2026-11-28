# UC-096: Incident: inconsistent MTU along the path

| | |
|---|---|
| Level | 5 - Expert |
| Area | Incidents |
| Source material | Day 5 Performance (MTU) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 35 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 41.2 s) |

## Goal

Diagnose large-packet failures caused by one hop with a small MTU and fix it.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Host MTU 9000; leaf1 swp1-2 MTU 1500 (wrong).
2. Symptom: small pings pass, `ping -M do -s 8972` fails.
3. Fix: MTU 9216 on the uplinks, apply, `ip route flush cache` on the host; the large ping passes.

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

# --- host1 (host) ---
ip link set eth2 mtu 9000

# --- host3 (host) ---
ip link set eth2 mtu 9000
```

## Automatic verification

```bash
make curriculum ID=96
```

Checks:

- the small ping passes
- the jumbo ping fails (MTU 1500 on the uplinks)
- jumbo passes after the MTU is fixed

## Questions and answers

<details><summary>Why can the symptom be deceptive?</summary>

Small pings, DNS and SSH keep working; only large-segment flows (jumbo RDMA/TCP) fail so the training job just looks hung.
</details>
