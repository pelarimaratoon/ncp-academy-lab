---
id: x-u5
module: x
order: 5
title: Cross-layer multi-tenancy and an incident handling method
summary: Tenant isolation control points at every layer, proving isolation with negative tests, and a six-step incident handling method with examples of a leaking tenant and ECMP polarization.
source: "Supplement (a recap of Days 1, 2, 4, and 5): general operational method"
minutes: 45
level: 5
objectives:
  - Map the tenant isolation mechanisms at every layer of an NCP cluster.
  - Explain the most common isolation failure points and how to prove isolation to an auditor.
  - Apply a six-step method to handle incidents.
  - Diagnose and fix a leaking tenant incident caused by a port in the wrong VLAN.
  - Diagnose and fix a slow fabric incident caused by ECMP polarization.
prereq: [d4-u9, d2-u5, d5-u5]
practice: [80, 92, 93, 94]
tags: [multi-tenant, isolation, incident, troubleshooting, audit, zero-trust]
---
## Why it matters

> [!NOTE] A recap and a method, not new slides
> The isolation mechanisms come from the earlier units; the incident method here is a general operational practice put together so you have a consistent order of work.

An NCP cluster serves many tenants at once. One port in the wrong VLAN or one wrong PKey can make one customer's data visible to another: a security incident and a contractual one. Conversely, a fabric that "looks healthy" but is slow can eat hours of work if you have no diagnosis method. This unit sums up those two skills.

## Tenant isolation per layer

| Layer | Mechanism | Who enforces it |
|---|---|---|
| **Compute fabric (InfiniBand)** | A PKey per tenant (full/limited), M_Key to protect management, multi-tenant SHARP | The SM and the HCA (Day 2 Unit 5) |
| **Tenant access (Ethernet)** | A VNI per tenant (L2), a VRF and L3VNI (L3), ACLs and a firewall at the edge | The leaf (EVPN-VXLAN, Day 4) |
| **Node** | BlueField-3 as the zero-trust boundary between the provider and tenant domains | The DPU (Day 1 Unit 2) |
| **Storage** | Storage network segmentation, access policy on the storage side, offload by BF3 | Storage and the network |
| **Orchestration** | Kubernetes namespaces with ResourceQuota and RBAC; Slurm partitions and accounts | The tenant control plane (Day 5 Unit 5) |
| **Management** | A control plane separate from compute; BCM RBAC, audit trail, LDAP | BCM (Day 5) |
| **Audit** | Infrastructure-as-Code as the source of truth, automatic validation, topology compare, logs | The operations team |

**The most common isolation failure points**: manual misconfiguration (a port in the wrong VLAN or VNI, a wrong PKey) and a management path that is not separated. The technology is rarely flawed; human error is the common cause.

**Proving isolation to an auditor**: run **automatic negative tests** (tenant A cannot reach tenant B) at every layer, run them periodically, and attach the results as evidence. A positive test alone ("A can reach A") does not prove isolation.

## The six-step incident method

1. **Symptom and impact**: what was reported, who is affected, since when, and what changed.
2. **A hypothesis per layer**: physical, link, L2, L3/BGP, overlay, host, application; start with the most likely and the cheapest to check.
3. **Evidence**: counters, tables (MAC, routes, FDB), session status, logs; do not change anything before there is evidence.
4. **A minimal fix**: change one thing, with a record and the ability to roll back.
5. **Verification**: a positive test and a **negative test**; make sure the symptom is gone and there are no side effects.
6. **Lessons**: the root cause, why it was not detected earlier, and the automation that prevents it (a test in the change pipeline, an alarm).

## Incident 1: a leaking tenant (UC-080 and UC-094)

**Symptom**: tenant B sees tenant A's hosts.

**Evidence**: audit the ports on the leaf: `bridge vlan show dev swp9` shows **VLAN 100** (tenant A's), when it should be **VLAN 200**. One of tenant B's ports was swapped into tenant A's VLAN.

**Fix**:

```bash
nv set interface swp9 bridge domain br_default access 200
nv config apply
```

**Verification**: repeat the negative test: tenant A's hosts no longer reach tenant B's hosts (the ping fails), while hosts within the same tenant can still reach each other.

**Lesson**: a manual change without validation triggers incidents. Prevention: a single source of truth (IaC), automatic post-change validation, and **auditing port configuration against the tenant inventory**. Add automatic negative tests to the change pipeline.

## Incident 2: a slow fabric from ECMP polarization (UC-093)

**Symptom**: throughput between servers is far below capacity and **one uplink is saturated** while the other uplink is loose.

**Evidence**: measure the distribution of flows per uplink (per-port counters, or a measurement script in the lab). Check the hash policy: on Linux `net.ipv4.fib_multipath_hash_policy` has the value 0 (hash on L3 only: source and destination IP).

**Root cause**: with an L3 hash, a few large IP pairs produce a few large flows and they all land on the same path. With an AI workload dominated by large flows, this is fatal.

**Fix** (on the Linux hosts in the lab):

```bash
sysctl -w net.ipv4.fib_multipath_hash_policy=1      # L3 + L4 hash (ports are included)
```

**Verification**: measure the distribution again; both uplinks are now used more evenly.

**Lesson**: on an AI fabric make sure the hash includes the port (or use adaptive routing), and monitor per-uplink utilization, not just the total.

> [!ANALOGY] For classic network engineers
> The six-step method is the same as a good NOC troubleshooting flow: observe, hypothesize, test, fix, verify, document. What is added here is the *negative test* as evidence, which is often forgotten.

> [!LAB] In this lab
> Runs for real: **tenant leakage from a misconfigured port** (UC-080), **a leaking-tenant incident with detection and a fix** (UC-094), and **ECMP polarization** (UC-093). **A cross-layer multi-tenant design** (UC-092) is a theory exercise with an answer key. The tenant lab starts with `make uc UC=2 A=up`.

## Common mistakes

- **Fixing before there is evidence.** Changing several things at once hides the cause.
- **Positive tests only.** Isolation is only proven by negative tests.
- **Not recording changes**, so a rollback is impossible.
- **Treating an incident as finished once the symptom goes away**, with no preventive automation.
- **Measuring only total throughput** and missing a single saturated uplink.
- **Separating tenants at only one layer.** Isolation must be layered.

## Summary

- Layered isolation: PKey/M_Key (IB), VNI/VRF/L3VNI (Ethernet), BF3, storage segmentation, namespaces and RBAC, management controls, audit.
- The most common failure point is manual misconfiguration; the proof of isolation is automatic negative tests.
- The method: symptom, hypothesis, evidence, minimal fix, verification (positive and negative), lessons.
- A leaking tenant: audit `bridge vlan show`, fix the port's VLAN, repeat the negative test.
- ECMP polarization: change the hash to include ports, then measure the distribution again.

## Quiz

1. What is the best way to prove to an auditor that tenants A and B are isolated?
   - [ ] Show that tenant A's hosts can reach other A hosts :: That is a positive test and does not prove isolation.
   - [x] Automatic negative tests (A cannot reach B) at every layer :: Correct. Automatic negative tests (A cannot reach B) at every layer, run periodically and attached as evidence; isolation can only be proven by the expected failure.
   - [ ] Show the approved network design document :: A design is not evidence of the actual state.
   - [ ] Shut down one tenant and watch the other :: That is not a proof.

2. Tenant B reports that it can see tenant A's hosts. What is the most informative first check on the leaf?
   - [ ] Raise the MTU of all tenant ports on the leaf and spine to 9216 :: Not related to tenant leakage.
   - [ ] `ibstat` on the leaf to see the tenant port status :: That is an InfiniBand tool, not an Ethernet leaf one.
   - [x] `bridge vlan show dev <tenant B port>` to see the VLAN :: Correct. `bridge vlan show dev <tenant B port>` shows the VLAN configured on that port; a port in the wrong VLAN is the most common cause.
   - [ ] Reboot both spines to refresh the MAC tables :: That does not point to the cause.

3. Throughput between servers is low and one uplink is saturated while the others are loose, with a few large flows. What is the strongest guess?
   - [ ] BFD is too aggressive so the uplink BGP sessions flap often :: BFD affects detection, not flow distribution.
   - [ ] The switch license has run out so port capacity is capped :: Not related to the traffic pattern.
   - [ ] The fiber cables are faulty on all the leaf uplinks at once :: One uplink is saturated, not all of them broken.
   - [x] ECMP polarization from an L3 hash; include the port in the hash :: Correct. Large flows pile up on one path because of the L3 hash; change the hash to include the port or use adaptive routing.

4. After fixing the port, what is the most complete verification?
   - [x] A positive test and a negative test, with no side effects :: Correct. A positive test (members of one tenant can reach each other) and a negative test (tenants cannot reach each other), with no side effects; both are needed to be sure the fix is right.
   - [ ] Wait for the next user report as proof of the fix :: Verification must be proactive.
   - [ ] Only check that the port is up and active :: Port status alone is not enough.
   - [ ] Delete the incident log so it does not cause confusion :: The log is needed for the lessons.

5. What is the last step that is often skipped in incident handling?
   - [ ] Replace the switch vendor used across the whole fabric :: Not relevant to operational lessons.
   - [ ] Blame the operator who ran the change :: Focus on the process, not on people.
   - [ ] Close the ticket as soon as the symptom is reported gone :: Closing the ticket is not a lesson.
   - [x] Record the root cause and add preventive automation :: Correct. Record the root cause and add preventive automation (a test in the pipeline, an alarm) so it does not recur; without that the same incident will return.
