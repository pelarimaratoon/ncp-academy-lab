# UC-116: Compute benchmark drill: nccl-tests, ib_write_bw, dcgmi

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Distributed compute |
| Source material | Day 1 U1, Day 2 hands-on, performa |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 30 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Memorize the GPU cluster validation commands (not executed: needs real GPUs/NICs).

## Steps

1. Write the command that runs an 8-GPU all-reduce.
2. Write the command that measures NIC bandwidth.
3. Write the GPU diagnostic commands.

## Drill (answer key)

```bash
./build/all_reduce_perf -b 8 -e 8G -f 2 -g 8
```
nccl-tests: sizes 8 B to 8 GiB, factor 2, 8 GPUs; look at the busbw column.

```bash
mpirun -np 16 -H n1:8,n2:8 ./build/all_reduce_perf -b 1G -e 8G -f 2 -g 1
```
Two nodes, 16 ranks (one GPU per rank); the result crosses the Ethernet/IB fabric.

```bash
ib_write_bw -d mlx5_0 -a --report_gbits   # server; then from the client: ib_write_bw -d mlx5_0 <server>
```
Measures RDMA Write bandwidth on one NIC; it should be close to line rate.

```bash
dcgmi diag -r 3
nvidia-smi topo -m
```
Level 3 GPU diagnostics and the topology matrix (NVLink/PCIe/NUMA).

```bash
NCCL_DEBUG=INFO NCCL_IB_HCA=mlx5 NCCL_SOCKET_IFNAME=eth0 ./all_reduce_perf ...
```
Environment variables to see which transport NCCL uses and to choose the NIC.

## Questions and answers

<details><summary>What is the correct validation order?</summary>

GPU diagnostics, NIC benchmark (ib_write_bw), then single-node NCCL, then multi-node; never start from a training job.
</details>
