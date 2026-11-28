# UC-111: Designing a lossless network: ECN, PFC or adaptive routing?

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3, Day 1 U2 |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 30 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Choose the right combination of congestion mechanisms for an AI training fabric.

## Steps

1. Write the goals: near-zero drop, low tail latency, no deadlock.
2. Map the roles of ECN, PFC, adaptive routing/packet spraying and buffers.
3. Decide where each is configured (NIC, leaf, spine).

## Solution

```bash
ECN + DCQCN : sender rate control, keeps queues short (the primary tool).
PFC         : lossless safety net on the RoCE priority only; XOFF threshold above the ECN threshold so ECN reacts first.
Adaptive routing / spraying : spreads load across uplinks (UC-093 shows ECMP polarization), reducing local congestion.
Buffer/headroom : compute per port (UC-105).
Operations  : PFC watchdog, monitor pause/ECN counters, separate traffic classes (UC-108).
```

## Questions and answers

<details><summary>Why must the ECN threshold be below XOFF?</summary>

So senders already slow down before PFC needs to pause; PFC is left for bursts that ECN had no time to control.
</details>
