# UC-019: Slurm vs Kubernetes for AI workloads

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Control Plane |
| Source material | Day 1 outline (K8s vs Slurm), Day 5 |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 10 min |
| Test status | not tested yet |

## Goal

Pick the right workload manager.

## Steps

1. List the workload characteristics: alternating multi-node batch, inference services, MLOps.

## Solution

```bash
Slurm: batch job queue for HPC/multi-node training, allocation-based scheduling.
Kubernetes: services/MLOps, inference, container-native; GPU Operator and Network Operator.
BCM can set up and manage both.
```

## Questions and answers

<details><summary>Can one cluster run both?</summary>

Yes, by splitting nodes or by policy; BCM supports Slurm and Kubernetes configuration (and an auto scaler between them).
</details>
