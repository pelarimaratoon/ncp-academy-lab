# UC-071: UFM: architecture, features and HA

| | |
|---|---|
| Level | 4 - Advanced |
| Area | InfiniBand |
| Source material | Day 2 U4 (UFM) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Explain what UFM manages and how its high availability works.

## Steps

1. Draw: UFM server, SM, SHARP aggregation manager, REST API, GUI, fabric.
2. Name the main features and the deployment forms.

## Solution

```bash
Function  : manages the Subnet Manager and SHARP services; automatic discovery, central device management, provisioning, software/FW upgrades.
Features  : fabric and cluster validation, network telemetry, traffic/performance/health monitoring, reports, comprehensive REST API, web GUI.
Forms     : software or appliance (1U, MLNX-OS); full management or monitoring-only mode.
HA        : at least two instances (an appliance pair) with heartbeat/synchronization (VIP, DRBD): one active, one standby.
```

## Questions and answers

<details><summary>Why manage the SM with UFM instead of standalone OpenSM?</summary>

UFM adds a GUI, telemetry, events, topology compare and integrated HA; standalone OpenSM only provides the SM function.
</details>

<details><summary>What is SHARP?</summary>

In-network aggregation: switches take part in the reduction to speed up collectives; managed by the Aggregation Manager.
</details>
