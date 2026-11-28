# UC-103: ECN enabled: marking replaces drops

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (QoS/RoCE), lab ECN |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 16.6 s) |

## Goal

Enable ECN on the senders so the switch marks (CE) instead of dropping on the same bottleneck.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Use the UC-102 configuration (100 Mbit bottleneck + RED ecn).
2. Enable ECN on the hosts: `sysctl -w net.ipv4.tcp_ecn=1` (host1 and host2).
3. Repeat `python3 validation/compute.py ecn-run --keep`.
4. `nv show qos`: hundreds of marks, almost no drops; throughput stays ~95 Mbit.

## Solution

```bash
# --- leaf1 ---
nv set interface swp8-9 bridge domain br_default access 10
nv set interface swp9 qos shaper rate 100
nv set qos congestion-control ecn on
nv set qos congestion-control min-threshold 30000
nv set qos congestion-control max-threshold 90000

# --- host1 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.1/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=1

# --- host2 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.2/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=1
```

## Automatic verification

```bash
make curriculum ID=103
```

Checks:

- ECN: marked >= 100, dropped < 100, throughput ~90+ Mbit

## Questions and answers

<details><summary>What does TCP do when it receives ECE?</summary>

It reduces cwnd as on loss but without a retransmission; with RoCE, DCQCN does this through CNPs.
</details>
