# UC-092: Designing multi-tenancy across all layers

| | |
|---|---|
| Level | 5 - Expert |
| Area | Design |
| Source material | Day 1 U2, Day 2 U5, Day 5 |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 45 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Design tenant isolation from the network to the orchestration and show the control point of each layer.

## Steps

1. Pick the mechanism for the compute fabric, tenant access, storage, orchestration and management.
2. Write down who/what enforces it and how to audit it.

## Solution

```bash
Compute fabric (IB)  : PKEY per tenant (full/limited), M_Key to protect management; multi-tenant SHARP.
Tenant access (Eth)  : VNI per tenant (L2) and VRF + L3 VNI (L3); BlueField-3 as the zero-trust boundary.
Storage               : storage network segmentation + access policy on the storage side; offloaded to BF3.
Orchestration         : Kubernetes namespaces + ResourceQuota + RBAC; Slurm partitions/accounts.
Management            : control plane isolated from compute; BCM RBAC, audit trail, LDAP.
Audit                 : IaC as the source of truth, automatic validation (like make verify), topology compare, logs.
```

## Questions and answers

<details><summary>What is the most common isolation failure point?</summary>

Manual misconfiguration (port in the wrong VLAN/VNI, wrong PKEY) and a management path that is not separated.
</details>

<details><summary>How do you prove isolation to an auditor?</summary>

Automated negative tests (tenant A cannot reach B) at every layer, run periodically and attached as evidence.
</details>
