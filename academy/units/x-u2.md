---
id: x-u2
module: x
order: 2
title: "Collective communication: all-reduce and NCCL"
summary: Collective operations, ring all-reduce, algbw and busbw, how NCCL works and its key environment variables, reading nccl-tests, and the straggler effect.
source: "Supplement (not from the NCP slides): general knowledge and public NCCL documentation"
minutes: 40
level: 5
objectives:
  - Name the main collective operations and why all-reduce dominates training.
  - Explain ring all-reduce (reduce-scatter and all-gather) and its data complexity.
  - Calculate algbw and busbw from measurement results.
  - Explain the role of NCCL, the transports it uses, and common environment variables.
  - Explain why one slow link holds back a whole job (the straggler).
prereq: [d1-u1, d2-u6]
practice: [112, 113, 114, 115, 116]
tags: [nccl, all-reduce, algbw, busbw, collective, straggler]
---
## Why it matters

> [!NOTE] Outside the training slides
> The NCP slides do not cover NCCL or all-reduce. This unit is added because **the whole reason for building a fast fabric** is this collective communication. The variables and commands follow the public NCCL documentation; **verify names and behavior on the version you use**.

When training is split across many GPUs, every iteration ends by **summing the gradients** from all the GPUs and sharing the result back: the **all-reduce** operation. When it is slow, its time becomes wasted iteration time directly. Understanding how it works and how to measure it lets you judge the fabric by numbers, not by gut feeling.

## Collective operations

| Operation | Function |
|---|---|
| **All-reduce** | Every GPU gets the reduced result (for example the sum) of the data from all GPUs; used for gradient synchronization |
| **Reduce-scatter** | The reduced result is split and every GPU gets one piece |
| **All-gather** | Every GPU collects the pieces from all GPUs |
| **Broadcast** | One GPU sends data to all |
| **All-to-all** | Every GPU sends a different piece to every other GPU (for example in mixture-of-experts models) |

All-reduce can be viewed as a reduce-scatter followed by an all-gather.

## Ring all-reduce

In a **ring**, the GPUs are arranged in a circle. Data of size S is split into n pieces (n = the number of GPUs).

1. **Reduce-scatter**: n-1 steps; in each step every GPU sends one piece to its neighbor and adds the piece it receives. Afterward every GPU holds one piece that is fully summed.
2. **All-gather**: another n-1 steps to spread the resulting pieces to all GPUs.

The total data sent by each GPU is **2 x (n-1)/n x S**. For a large n it approaches 2S, that is, it **does not grow** with the number of GPUs, so the ring is bandwidth-efficient. At large scale the **tree** algorithm is also used to cut latency; NCCL picks the algorithm according to the message size and the topology.

## algbw and busbw

Two numbers are reported by `nccl-tests`:

```text
algbw = data size / time
busbw = algbw x correction factor
factor for all-reduce = 2 x (n-1) / n
```

**busbw** is designed to be directly comparable with the hardware bandwidth (link or NVLink) **independent of the number of GPUs**. Example (UC-115): 8 GPUs, 1 GiB of data, a time of 6 ms:

```text
algbw = 1.0737 GB / 0.006 s = 178.96 GB/s
busbw = 178.96 x 2 x 7 / 8 = 178.96 x 1.75 = 313.2 GB/s
```

Compare busbw with the relevant link or NVLink speed to judge efficiency. If it is far below, there is a bottleneck somewhere the collective passes through.

## NCCL

**NCCL** (NVIDIA Collective Communications Library) implements collective operations for GPUs. In broad strokes, it works like this:

- **Detects the topology**: NVLink, PCIe, NICs, and the distances between devices (similar to `nvidia-smi topo -m`).
- **Builds rings and trees** and several parallel *channels*.
- **Chooses the transport**: NVLink/P2P and shared memory inside a node; **InfiniBand/RoCE verbs (RDMA)** between nodes; and **TCP sockets** as the slowest fallback.

Common environment variables (check the documentation for your version):

```bash
export NCCL_DEBUG=INFO                 # initialization log: topology, rings, the chosen transport
export NCCL_SOCKET_IFNAME=eth0         # the interface for bootstrap and socket transport
export NCCL_IB_HCA=mlx5_0,mlx5_1       # the HCAs that may be used
export NCCL_IB_GID_INDEX=3             # the RoCE GID index (wrong index = link-local GID, QPs do not connect)
```

A classic symptom: NCCL "falls back" to TCP sockets (the log says `NET/Socket`) because RDMA was not detected; throughput collapses. Always check the `NCCL_DEBUG=INFO` log to make sure it uses `NET/IB`.

## Reading nccl-tests

```bash
./all_reduce_perf -b 8 -e 8G -f 2 -g 8     # message size 8 B to 8 GB, doubling, 8 GPUs
```

Important columns: `size`, `time`, **`algbw`**, **`busbw`**, and `#wrong` (must be 0: the result is correct). Look at busbw at large message sizes (near the plateau) as a measure of capacity, and at small sizes as a measure of latency.

## The straggler effect

A collective only finishes when **all** participants finish. That is why **one slow link** (a bad cable, a downtrained port, congestion) lowers the speed of the whole job. In the lab: throttling one host to be very slow makes the busbw of the whole job drop drastically (UC-113). Conversely, a fabric with **ECMP** still completes the all-reduce with a correct result when one uplink dies, because the traffic moves to another path (UC-114).

> [!ANALOGY] For classic network engineers
> All-reduce is like a *synchronous barrier* workload: the group's speed is the speed of its slowest member. busbw is like an "effective throughput per link" normalized so it can be compared with the link capacity, like checking utilization on the interface side.

> [!LAB] In this lab
> No GPUs. What is available: **a real ring all-reduce over TCP** among four hosts on the BGP fabric (UC-112, the sum result is verified), **a one-link bottleneck** (UC-113), **an uplink failure** (UC-114), **algbw and busbw calculations** (UC-115), and **a drill on the validation commands** `nccl-tests`, `ib_write_bw`, and `dcgmi` (UC-116).

## Common mistakes

- **Comparing algbw directly with the link speed.** Use busbw.
- **Ignoring the NCCL log.** Symptom: the job runs slowly; the cause is NCCL using `NET/Socket`.
- **A wrong `NCCL_IB_GID_INDEX` on RoCE**, which selects a link-local GID so QPs do not connect across subnets in a routed fabric.
- **Testing at a single message size.** Look at the curve from small sizes (latency) to large ones (bandwidth).
- **Blaming the GPUs** when one slow link is holding back the whole collective.

## Summary

- All-reduce = reduce-scatter + all-gather; a ring sends 2 x (n-1)/n x S of data per GPU.
- busbw = algbw x 2(n-1)/n for all-reduce; compare busbw with the hardware bandwidth.
- NCCL detects the topology, builds rings/trees, and picks the transport (NVLink, IB/RoCE, socket).
- Check `NCCL_DEBUG=INFO` to make sure the RDMA transport is used.
- One slow link holds back the whole collective; ECMP keeps the collective alive when an uplink fails.

## Quiz

1. Eight GPUs run a 1 GiB all-reduce in 6 ms. algbw is about 179 GB/s. What is busbw?
   - [ ] About 1,430 GB/s :: A factor of 8 does not apply to all-reduce.
   - [ ] 179 GB/s :: That is algbw; busbw is multiplied by a correction factor.
   - [ ] About 90 GB/s :: That is half of algbw; the direction of the correction is wrong.
   - [x] About 313 GB/s :: Correct. 179 x 2 x 7/8 = 179 x 1.75.

2. Why does the total data sent by each GPU in a ring all-reduce not grow much when GPUs are added?
   - [ ] Because NCCL compresses the data automatically before sending :: There is no such built-in compression.
   - [ ] Because the ring is cancelled and replaced at large n :: The ring is still used.
   - [ ] Because only the first GPU in the ring sends :: All GPUs send.
   - [x] Because each GPU sends about 2 x (n-1)/n x S, which approaches 2S :: Correct. The data per GPU is about 2 x (n-1)/n x S, which approaches 2S and stays nearly constant for large n; that is why the ring is bandwidth-efficient.

3. The NCCL log shows the `NET/Socket` transport on a cluster that has InfiniBand. What is the impact and the action?
   - [x] RDMA is not used and throughput drops; check the HCA and NCCL_IB_* :: Correct. RDMA is not being used so throughput drops; check the HCA selection, the driver, and the NCCL_IB_* variables. Make sure NCCL picks `NET/IB`.
   - [ ] InfiniBand must be turned off so NCCL uses sockets only :: On the contrary, NCCL needs to use it.
   - [ ] It is normal; the socket transport is faster than RDMA :: Sockets are far slower and use the CPU.
   - [ ] It is just an ordinary informational message with no performance impact :: The performance impact is large.

4. One host in a 32-GPU job is limited to 30 Mbit by a configuration mistake. What happens to the busbw of the whole job?
   - [x] It drops drastically: the collective waits for the slowest participant :: Correct. A collective only finishes when all participants finish (a straggler); one slow link sets the speed of everything.
   - [ ] No change, because only one host slows down :: That ignores the barrier effect.
   - [ ] It rises because there is less traffic from that host on the fabric :: That makes no sense.
   - [ ] Only about 1/32 of the job slows down :: A collective waits for the slowest participant.

5. When one leaf uplink dies in an ECMP fabric, the all-reduce still completes with a correct result. Why?
   - [ ] Because the switch stores the data until the link returns :: There is no such storage.
   - [ ] Because all-reduce does not need the network between nodes :: It does need the network.
   - [x] The traffic moves to another ECMP path after routing converges :: Correct. The traffic moves to another ECMP path after routing converges, so connectivity stays available (possibly at reduced capacity); the resilience comes from having multiple paths.
   - [ ] NCCL copies the result again from the log of a previous job :: NCCL does not do that.
