# UC-093: Incident: slow fabric caused by ECMP polarization

| | |
|---|---|
| Level | 5 - Expert |
| Area | Incidents |
| Source material | UC3 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 35 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:19, 33.2 s) |

## Goal

Diagnose and fix traffic piling up on a single uplink.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Symptom: throughput between servers is far below capacity and one uplink is saturated.
2. Measure the distribution: `python3 validation/usecases.py uc3-measure`.
3. Root cause: hash policy 0 (L3). Fix: `sysctl -w net.ipv4.fib_multipath_hash_policy=1`.
4. Measure again.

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
make curriculum ID=93
```

Checks:

- the incident is reproduced: one uplink >= 90%
- after the fix the traffic is balanced

## Questions and answers

<details><summary>Why is the L3 hash bad for AI?</summary>

A few large IP pairs produce few big flows; without ports in the hash they pile onto the same path.
</details>
