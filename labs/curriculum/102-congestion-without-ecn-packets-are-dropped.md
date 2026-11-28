# UC-102: Congestion without ECN: packets are dropped

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (QoS/RoCE), lab ECN |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:45, 16.7 s) |

## Goal

Create a 100 Mbit bottleneck on leaf1 swp9 and see packets dropped when the sender does not use ECN.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. On leaf1: `nv set interface swp9 qos shaper rate 100` (an nv-lite lab extension that creates the bottleneck) and enable RED: `nv set qos congestion-control ecn on` with Kmin 30,000 and Kmax 90,000.
2. host1 and host2 share subnet 10.9.0.0/24 (VLAN 10) with `tcp_ecn=0`.
3. Run 4 iperf3 streams from host1 to host2: `python3 validation/compute.py ecn-run --keep`.
4. `nv show qos` on leaf1: marked 0, dropped large.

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
sysctl -w net.ipv4.tcp_ecn=0

# --- host2 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.2/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=0
```

## Automatic verification

```bash
make curriculum ID=102
```

Checks:

- TCP without ECN: RED drops packets (dropped >= 100), marked 0

## Questions and answers

<details><summary>Why does RED drop packets here?</summary>

Packets without the ECT bit must not be marked, so the only way to signal congestion is to drop them.
</details>

<details><summary>What do drops do to RDMA?</summary>

RoCE is very sensitive to packet loss (go-back-N), which is why AI networks use ECN/PFC to stay close to zero drop.
</details>
