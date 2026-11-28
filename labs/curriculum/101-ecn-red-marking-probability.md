# UC-101: ECN (RED) marking probability

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (QoS/RoCE), Day 1 U2 |
| Type | CALC, computed and verified in Python |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the probability that a switch marks a packet CE at a given queue depth.

## Steps

1. RED marks linearly between Kmin and Kmax: p = Pmax x (q - Kmin) / (Kmax - Kmin).
2. Compute it for Kmin=30,000 B, Kmax=90,000 B, Pmax=0.02 and a 60,000 B queue.
3. Below Kmin nothing is marked; above Kmax every packet is marked.

## Solution

Verified expression: `0.02*(60000-30000)/(90000-30000)` = **0.01**

```
p = 0.02 x 30,000 / 60,000 = 0.01 (1%). At 90,000 B or more marking reaches 100% in common switch ECN implementations.
```

## Automatic verification

```bash
make curriculum ID=101
```

## Questions and answers

<details><summary>Why start marking before the buffer is full?</summary>

So senders slow down before packets are lost; ECN signals congestion without dropping packets.
</details>
