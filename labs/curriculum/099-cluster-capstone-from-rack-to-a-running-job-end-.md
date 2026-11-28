# UC-099: Cluster capstone: from rack to a running job (end-to-end checklist)

| | |
|---|---|
| Level | 5 - Expert |
| Area | Capstone |
| Source material | All Day 1-5 |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 60 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Compose the full validation order before the cluster is handed to tenants.

## Steps

1. Order the layers from physical to application.
2. Write the pass criteria for each layer.

## Solution

```bash
1 Physical/OOB  : power, cabling (LLDP/PTM match the plan), BMC reachable on the management network.
2 Provisioning  : BCM: nodes discovered, category and software image correct, nodes boot and synchronize.
3 Ethernet      : BGP unnumbered underlay + BFD up, ECMP, consistent MTU, EVPN/VNI per tenant, negative isolation tests.
4 InfiniBand    : SM master (UFM HA), complete LID/LFT, clean ibdiagnet (speed/width, counters), partitions per tenant.
5 Storage       : read/write throughput from all nodes; checkpoint test.
6 GPU           : dcgmi diag, nvidia-smi topo, MIG as planned, NIC benchmark (ib_write_bw) near line rate with correct NUMA.
7 Orchestration : Slurm/K8s; GPU/Network Operator; tenant quotas and namespaces.
8 Security      : RBAC, audit, zero trust, separated control plane.
9 Application   : a multi-node NCCL all-reduce job meets the bus bandwidth target.
```

## Questions and answers

<details><summary>Which order must not be reversed?</summary>

Physical and network must be healthy before blaming the application; benchmark the NIC before NCCL; NCCL before production jobs.
</details>
