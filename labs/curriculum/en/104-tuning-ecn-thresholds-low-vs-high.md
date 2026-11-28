# UC-104: Tuning ECN thresholds: low vs high

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (QoS/RoCE), tuning |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:46, 33.4 s) |

## Goal

Compare the number of marks with low thresholds (Kmin 5 KB, Kmax 15 KB) and high thresholds (150 KB / 400 KB) under the same load.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Run `python3 validation/compute.py ecn-run --min 5000 --max 15000`.
2. Run again with `--min 150000 --max 400000`.
3. Compare the marked column: low thresholds mark far more, so queues (latency) are shorter, at the risk of lower throughput if too aggressive.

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
make curriculum ID=104
```

Checks:

- low thresholds produce >= 5x more marks

## Questions and answers

<details><summary>How do you choose Kmin and Kmax in production?</summary>

Kmin about one hop BDP, Kmax a few times Kmin, then tune with real load tests; too low cuts throughput, too high adds latency and overflow risk.
</details>
