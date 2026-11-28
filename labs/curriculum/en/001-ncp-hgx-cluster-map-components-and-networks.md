# UC-001: NCP HGX cluster map: components and networks

| | |
|---|---|
| Level | 1 - Beginner |
| Area | NCP Architecture |
| Source material | Day 1 U2 (NCP HGX Overview) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 20 min |
| Test status | not tested yet |

## Goal

Name the components of the NCP HGX H100 reference architecture and the role of each network: the mental map for every following use case.

## Steps

1. Draw on paper: HGX compute node, leaf, spine, storage, management switch.
2. Name each network: E-W compute, N-S tenant/in-band, high-speed storage, outer ring (data lake), out-of-band.
3. Write the technology and purpose of each, then compare with the solution.

## Solution

```bash
E-W compute fabric : InfiniBand NDR (QM9790), 8 rails, non-blocking fat tree; 8 ConnectX-7 per HGX (one per GPU)
N-S tenant access  : Ethernet (SN5600), BlueField-3 2x200GbE per HGX; also carries high-performance storage
High-speed storage : storage converged with tenant access (or a separate fabric)
Outer ring storage : data lake / raw data, minimal requirements
Out-of-band mgmt   : 1GbE, monitors and manages every DC device
Reference scale    : 2K-rail POD, 8 SU per POD, up to 16,384 GPUs (8 PODs x 2K)
```

## Questions and answers

<details><summary>Why are the compute fabric and the storage/in-band networks separate?</summary>

So compute performance is not disturbed by storage/tenant traffic and security isolation is easier (the reference architecture calls for independent storage and in-band fabrics for maximum performance).
</details>

<details><summary>What is the role of BlueField-3 in every HGX?</summary>

A DPU for storage/in-band: it offloads and accelerates storage, enables zero-trust bare-metal-as-a-service and separates the infrastructure from the tenant workload.
</details>
