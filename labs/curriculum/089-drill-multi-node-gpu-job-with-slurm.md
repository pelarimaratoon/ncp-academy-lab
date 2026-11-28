# UC-089: Drill: multi-node GPU job with Slurm

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Slurm |
| Source material | Day 1 outline (Slurm), Day 5 |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Write an sbatch script for 2 nodes x 8 GPUs (a general summary; not executed: there is no Slurm).

## Steps

1. Decide the nodes, tasks per node and GPUs per node.
2. Submit with sbatch and watch with squeue.

## Drill (answer key)

```bash
#!/bin/bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=8
#SBATCH --gres=gpu:8
#SBATCH --time=01:00:00
srun python train.py
```
Two nodes, one task per GPU, 8 GPUs per node through gres.

```bash
sbatch job.sh
squeue -u $USER
sinfo -N -l
```
Submit the job, see the queue, see the node status.

```bash
scancel <jobid>
```
Cancel a job.

## Questions and answers

<details><summary>Why one task per GPU?</summary>

Every framework rank (e.g. PyTorch DDP) owns one GPU; srun spreads the ranks across all GPUs.
</details>
