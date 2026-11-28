# UC-068: Drill: the ibdiagnet fabric debug flow

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | InfiniBand |
| Source material | Day 2 U3 (ibdiagnet) |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Memorize the debug process and how to read the ibdiagnet summary (a proprietary tool, not in the simulator).

## Steps

1. Write the 5-step debug order, then compare with the key.

## Drill (answer key)

```bash
ibdiagnet -pc
```
Step 1: clear all counters and start the test.

```bash
(wait 30-60 minutes while running MPI traffic on all nodes)
```
Step 2: give errors time to appear.

```bash
ibdiagnet -ls 50 -lw 4x -P all=1
```
Step 3: check errors above the threshold; verify link speed/width.

```bash
(fix: reseat or replace the cable, switch port, or HCA)
```
Step 4: fix the problem links.

```bash
repeat from step 1
```
Step 5: repeat until the fabric is clean.

## Questions and answers

<details><summary>What is in the default output?</summary>

ibdiagnet.log, .lst (nodes/ports/links), .fdbs (forwarding tables), .sm, .pm (counters), .pkey, .db_csv.
</details>

<details><summary>What do the severities mean?</summary>

I = informational, W = warning, E = error.
</details>
