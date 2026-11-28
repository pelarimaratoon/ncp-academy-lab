# UC-112: 4-node ring all-reduce over the fabric

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Distributed compute |
| Source material | Day 1 U1-U2 (collective), lab compute |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 30 min |
| Test status | PASSED (verified automatically) (2026-11-27 20:47, 27.1 s) |

## Goal

Run a real ring all-reduce (reduce-scatter + all-gather) over TCP between host1-host4 on the BGP fabric and verify the sum is correct.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Make sure the BGP unnumbered fabric is up (`make solve P=05`, wait ~25 s).
2. Run `python3 validation/compute.py allreduce --mb 4`.
3. Each rank holds the value rank+1; the result is correct when every element = 1+2+3+4 = 10 (correct=yes).
4. busbw = 2(n-1)/n x size / time; similar to the nccl-tests metric.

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
make curriculum ID=112
```

Checks:

- 4-rank all-reduce completes with the correct result

## Questions and answers

<details><summary>How is this different from NCCL?</summary>

This is a Python ring all-reduce on CPU; NCCL uses GPUs, NVLink and RDMA. The traffic pattern and busbw formula are the same so the fabric can be tested before GPUs are available.
</details>
