# UC-087: Kubernetes manifest: a 1-GPU Pod and a namespace quota

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Kubernetes |
| Source material | Day 5 U5.2 (namespace quota, GPU) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:19, 1.0 s) |

## Goal

Write a Pod that requests 1 GPU and a namespace ResourceQuota, with the skeleton validated automatically.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Pod: CUDA image, command nvidia-smi, `resources.limits.nvidia.com/gpu: 1`.
2. Namespace tenant-a with a ResourceQuota `requests.nvidia.com/gpu: "4"`.

## Solution

```bash
apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}
```

## Automatic verification

```bash
make curriculum ID=87
```

Checks:

- the Namespace/ResourceQuota/Pod manifest is valid

## Questions and answers

<details><summary>What makes a pod fail to start when the quota is exhausted?</summary>

The ResourceQuota rejects pods that exceed the namespace's total GPU requests; the pod is rejected at admission.
</details>
