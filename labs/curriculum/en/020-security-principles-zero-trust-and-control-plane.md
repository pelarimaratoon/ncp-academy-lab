# UC-020: Security principles: zero trust and control plane isolation

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Security |
| Source material | Day 1 U2 (zero trust), Day 2 U5 |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 15 min |
| Test status | not tested yet |

## Goal

Name the security principles of the reference architecture and the mechanisms that implement the isolation.

## Steps

1. List the challenges: multi-tenancy, a growing attack surface.
2. Pair them with mechanisms: BF3, IB partitions, VNI, namespaces.

## Solution

```bash
Zero trust        : infrastructure isolated from the tenant workload (BlueField-3, bare-metal-as-a-service).
Control plane      : separated from compute.
Network isolation  : InfiniBand through PKEY (and M_Key), Ethernet through VLAN/VNI/VRF.
Orchestration      : Kubernetes namespaces with quotas; RBAC and audit in BCM.
```

## Questions and answers

<details><summary>What is the difference between PKEY and M_Key?</summary>

PKEY separates data traffic partitions; M_Key protects management access to InfiniBand ports/nodes.
</details>
