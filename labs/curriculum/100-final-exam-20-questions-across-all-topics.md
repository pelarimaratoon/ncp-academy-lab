# UC-100: Final exam: 20 questions across all topics

| | |
|---|---|
| Level | 5 - Expert |
| Area | Exam |
| Source material | All material |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 60 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Measure mastery of the whole curriculum. Answer without looking at the solutions, then compare.

## Steps

1. Answer the 20 questions in the answers section (keep the answers hidden at first).
2. Score: >= 16 correct = ready; 12-15 = repeat the use cases of the areas you missed; < 12 = repeat from the earlier levels.

## Questions and answers

<details><summary>1. Name three separate networks in the NCP HGX architecture.</summary>

E-W compute (InfiniBand), N-S tenant/in-band (Ethernet), storage; plus out-of-band management.
</details>

<details><summary>2. Why do the spines in eBGP-everywhere share one ASN?</summary>

It simplifies things (transit only); the consequence is that spines do not see each other's loopbacks because of AS-path loop prevention.
</details>

<details><summary>3. Compute IB 400G bandwidth, MTU 4092, overhead 42 B.</summary>

400 x 4092/4134 = 395.9 Gbps.
</details>

<details><summary>4. What determines the LID and who assigns it?</summary>

The Subnet Manager at initialization; different from the factory GUID.
</details>

<details><summary>5. PKEY communication rules?</summary>

full-full yes, full-limited yes, limited-limited no.
</details>

<details><summary>6. Why BFD for an AI fabric?</summary>

Sub-second convergence; a 9-second BGP timer stops the training job.
</details>

<details><summary>7. What is ECMP polarization and its fix?</summary>

Large flows pile onto one path because of the L3 hash; L4 hash/flowlet/adaptive routing/spraying.
</details>

<details><summary>8. VXLAN overhead and a safe underlay MTU?</summary>

50 bytes; an underlay of 9216 for 9000-byte hosts.
</details>

<details><summary>9. VNI vs VLAN?</summary>

A VLAN is local per leaf; a VNI is global per overlay segment.
</details>

<details><summary>10. What are EVPN Type-2, Type-3 and Type-5?</summary>

MAC/IP, inclusive multicast (VTEP flood list), IP prefix.
</details>

<details><summary>11. Why does symmetric routing scale better?</summary>

Leaves do not need every subnet; routing at ingress and egress through the L3 VNI.
</details>

<details><summary>12. Why is an inconsistent MTU dangerous?</summary>

Large packets are dropped while small pings stay normal, so it is hard to detect.
</details>

<details><summary>13. What is MIG and its limit?</summary>

GPU partitioning into up to 7 isolated instances per GPU; 56 per 8-GPU system.
</details>

<details><summary>14. Node category vs software image in BCM?</summary>

A category = shared configuration; an image = the node's filesystem contents.
</details>

<details><summary>15. Role priorities in BCM?</summary>

Category 250, overlay 500 default (0-1000 except 250/750), node 750.
</details>

<details><summary>16. What does ibdiagnet -pc do?</summary>

Clears the counters before a test period.
</details>

<details><summary>17. What does UFM topology compare do?</summary>

Compares the current topology with the master snapshot to find changes.
</details>

<details><summary>18. What does the GPU Operator do?</summary>

Automates the driver, toolkit, device plugin, DCGM exporter and MIG manager.
</details>

<details><summary>19. Why does training need fast reads and cache?</summary>

The dataset is read repeatedly every epoch in random order.
</details>

<details><summary>20. How do you prove tenant isolation?</summary>

Automatic negative tests at each layer and configuration audits, not only positive tests.
</details>
