# UC-042: Drill: nvidia-smi and DCGM

| | |
|---|---|
| Level | 2 - Basic |
| Area | GPU tools |
| Source material | Day 1 outline (DCGM), Day 1 U4 |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 20 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Memorize the basic GPU diagnostic commands and what they mean (not executed: there is no GPU).

## Steps

1. Write the command for each question, then compare with the key.

## Drill (answer key)

```bash
nvidia-smi
```
Summary of GPUs, driver, memory, processes; plus the MIG devices section when MIG is enabled.

```bash
nvidia-smi -L
```
List of GPUs and UUIDs (and MIG devices).

```bash
nvidia-smi topo -m
```
Topology matrix: NVLink (NV#), PIX/PXB/PHB/SYS to NICs and CPU affinity.

```bash
dcgmi discovery -l
```
The GPUs known to DCGM.

```bash
dcgmi diag -r 1
```
Level 1 diagnostic (quick); levels 2/3 are deeper and longer.

## Questions and answers

<details><summary>When do you use dcgmi diag instead of nvidia-smi?</summary>

nvidia-smi for a quick status; dcgmi diag to validate health (stress, memory, PCIe) before handing GPUs to a tenant.
</details>
