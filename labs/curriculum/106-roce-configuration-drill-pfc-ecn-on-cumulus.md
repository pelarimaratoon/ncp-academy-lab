# UC-106: RoCE configuration drill: PFC + ECN on Cumulus

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 3 (QoS/RoCE) |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Memorize the RoCE QoS configuration flow on NVIDIA Spectrum/Cumulus switches.

## Steps

1. Write the command that enables the lossless RoCE profile.
2. Write the command that sets the ECN thresholds per traffic class.
3. Write the command that checks PFC and pause counters.
4. Compare with the key; always verify syntax against your release documentation.

## Drill (answer key)

```bash
nv set qos roce enable on
nv set qos roce mode lossless
nv config apply
```
Enables the built-in RoCE profile (PFC on priority 3 and ECN) in lossless mode.

```bash
nv set qos congestion-control default-global traffic-class 3 min-threshold 500000 max-threshold 1500000 ecn enabled
```
Sets ECN/RED thresholds for the RoCE traffic class; the profile name and syntax can differ per release.

```bash
nv show qos roce
nv show qos pfc
nv show interface swp1 qos pfc
```
Checks RoCE and PFC state; the pause counters (tx/rx) show which port is pausing.

```bash
nv set qos congestion-control ecn on   # in this lab's nv-lite
```
In this lab's nv-lite the command is rendered as `tc qdisc ... red ecn` on all swp ports; PFC is recorded but not enforced (veth has no DCB).

## Questions and answers

<details><summary>Why does RoCE use PFC and ECN together?</summary>

ECN keeps queues short by slowing senders (DCQCN); PFC is the lossless safety net so bursts do not drop.
</details>
