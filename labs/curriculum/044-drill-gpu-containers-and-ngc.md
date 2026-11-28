# UC-044: Drill: GPU containers and NGC

| | |
|---|---|
| Level | 2 - Basic |
| Area | Container |
| Source material | Day 1 outline (NGC, Docker) |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 15 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Know the flow of running a GPU container from the NGC registry (not executed: there is no GPU).

## Steps

1. Write the command that runs a container with access to all GPUs and checks the GPUs inside it.

## Drill (answer key)

```bash
docker run --rm --gpus all nvcr.io/nvidia/pytorch:<tag> nvidia-smi
```
Runs nvidia-smi inside an NGC container with all GPUs (needs the NVIDIA Container Toolkit).

```bash
docker images
```
Images already in the local cache; a cache shortens image pull time on a node.

## Questions and answers

<details><summary>Why use NGC images?</summary>

Tested and optimized by NVIDIA (CUDA, cuDNN, NCCL) so results are consistent across nodes.
</details>
