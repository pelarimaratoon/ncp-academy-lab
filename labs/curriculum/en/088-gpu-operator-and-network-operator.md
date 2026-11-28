# UC-088: GPU Operator and Network Operator

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Kubernetes |
| Source material | Day 5 U5.2 (GPU and Network Operator) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 20 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Explain the components the operators install so pods can use GPUs and RDMA NICs (a general summary; compare with the slides).

## Steps

1. List the components per operator.
2. Explain what changes when a node is added.

## Solution

```bash
GPU Operator    : automates the NVIDIA driver, container toolkit, device plugin (resource nvidia.com/gpu), DCGM exporter, feature discovery, MIG manager.
Network Operator: automates the MOFED driver, RDMA/SR-IOV device plugin, secondary CNI (e.g. Multus) so pods get an RDMA interface.
New node        : the operator installs the components on nodes labelled GPU/NIC automatically.
```

## Questions and answers

<details><summary>Why use an operator instead of installing drivers by hand?</summary>

Consistent versions, coordinated upgrades and self-healing through the Kubernetes controller pattern.
</details>
