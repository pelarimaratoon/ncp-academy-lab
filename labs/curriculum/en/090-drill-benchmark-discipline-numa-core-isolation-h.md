# UC-090: Drill: benchmark discipline (NUMA, core isolation, hugepages)

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Performance |
| Source material | Day 5 Basic Performance Training |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 30 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Prepare the benchmark environment so results come close to line rate (not executed: there is no NIC/GPU).

## Steps

1. Pick cores on the same NUMA node as the NIC.
2. Isolate cores from the OS scheduler.
3. Allocate hugepages to reduce memory overhead.

## Drill (answer key)

```bash
taskset -c 10 ib_write_bw -d mlx5_2 ...
```
Pins the process to core 10 on NUMA 0 (the CX7 NIC sits on NUMA 0: cores 0-51,104-155).

```bash
grubby --update-kernel=ALL --args="isolcpus=20-30,40-45 nohz_full=20-30,40-45 rcu_nocbs=20-30,40-45"
```
Takes the cores out of general scheduling so they are fully available to the benchmark.

```bash
grubby --update-kernel=ALL --args="default_hugepagesz=1G hugepagesz=1G hugepages=80"
```
Reserves 80 hugepages of 1 GB: large-block memory allocation, fewer page table entries.

```bash
dmidecode | grep -i 'Configured Mem'
```
Checks the DIMMs and their speed: TCP tests need a lot of memory bandwidth.

## Questions and answers

<details><summary>Why does NUMA matter?</summary>

Memory/NIC access across NUMA nodes is slower; pin the process to the NUMA node where the NIC is installed.
</details>

<details><summary>When is a benchmark CPU-bound?</summary>

TCP, message rate and medium-size RDMA bandwidth: the CPU does a lot of work per packet.
</details>
