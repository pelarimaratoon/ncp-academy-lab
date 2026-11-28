# UC-072: UFM: traffic map, health and topology compare

| | |
|---|---|
| Level | 4 - Advanced |
| Area | InfiniBand |
| Source material | Day 2 U4 (UFM dashboard) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Read the UFM dashboard to find faulty devices and topology changes.

## Steps

1. Study the traffic map tiers and the meaning of the BW vs CBW bars.
2. Explain the master topology snapshot and the comparison reports.

## Solution

```bash
Tier 1: traffic injected by all adapters.    Tier 2: edge switch -> core (leaf -> spine).
Tier 3: core -> edge switch (spine -> leaf).  Tier 4: edge switch -> adapter.
Green bar = bandwidth (%), red = congested bandwidth (CBW, %); min/average/max are shown.
Topology Compare: the master snapshot is stored as the reference (e.g. /opt/ufm/files/periodicTopo/master.topo); daily and custom reports compare the new state.
Health: system health logs, SM fabric logs, events filtered by severity/time/word; event thresholds and TTL are configurable.
```

## Questions and answers

<details><summary>Which tier shows a hot spot in the spines?</summary>

Tiers 2 and 3 (leaf to spine and back); high red CBW means congestion there.
</details>
