# UC-002: GPU vs CPU and the AI, HPC and graphics use cases

| | |
|---|---|
| Level | 1 - Beginner |
| Area | GPU Fundamentals |
| Source material | Day 1 U1 (Intro to GPU Computing) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 15 min |
| Test status | not tested yet |

## Goal

Explain why AI/HPC runs on GPUs and why the network becomes part of compute performance.

## Steps

1. Compare CPU (few complex cores) with GPU (thousands of simple cores) for matrix operations.
2. Name the three use case groups: graphics, AI, HPC.
3. Explain why one node is not enough for large models.

## Solution

```bash
CPU: complex instructions, few cores. GPU: simple instructions, far more cores, data processed in parallel.
AI/HPC: the workload is too large for one node -> spread over many nodes -> GPU-to-GPU communication (collectives) becomes the bottleneck -> the network decides performance.
```

## Questions and answers

<details><summary>Why does the inter-node network affect training time?</summary>

Every iteration the GPUs exchange gradients (all-reduce). If the network is slow or congested the GPUs wait and utilization drops.
</details>
