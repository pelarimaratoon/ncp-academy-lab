---
id: x-u6
module: x
order: 6
title: "Capstone and final exam: from rack to running job"
summary: Three closing projects (an Ethernet fabric, an InfiniBand runbook, an end-to-end checklist), the nine-layer validation order, and how to use the final exam and the practice exam to measure readiness.
source: "Supplement (a recap of all of Days 1-5)"
minutes: 60
level: 5
objectives:
  - Build a cluster validation order from the physical layer to the application, with pass criteria for each layer.
  - Build a rail-optimized Ethernet fabric from scratch until it passes automatic verification.
  - Run the daily InfiniBand fabric runbook and recover from failure scenarios.
  - Determine the order that must not be reversed during validation.
  - Measure readiness with the final exam and the practice exam.
prereq: [x-u3, x-u4, d5-u7]
practice: [97, 98, 99, 100]
tags: [capstone, checklist, validation, exam, runbook, end-to-end]
---
## Why it matters

The earlier units trained the pieces. Real work demands that you **hand over a working cluster**, from an empty rack to a tenant that can run jobs. The capstone forces you to combine everything in the right order and to prove it with checks, not with belief.

## Three capstone projects

| Project | What you do | Passes when |
|---|---|---|
| **Ethernet capstone** (UC-097) | Build a rail-optimized underlay from scratch: BGP unnumbered and BFD, 4 rails, 2 spines | All the automatic checks pass (`make verify P=uc1`) |
| **InfiniBand capstone** (UC-098) | Run the daily checks: SM, inventory, links, paths, counters; then a failure scenario until recovery | The runbook is complete and the fabric returns to a healthy state |
| **Cluster capstone** (UC-099) | Compose the full validation order before a cluster is handed to a tenant | The list of layers and pass criteria is sensible and in order |

The Ethernet capstone is done in the `uc1` lab, and the InfiniBand capstone in the simulator (`make ib-up`). Do it yourself first; only then look at the solution.

## The nine-layer validation order

This order is the framework for handing over a cluster. Every layer has a measurable pass criterion:

| # | Layer | Pass criteria |
|---|---|---|
| 1 | **Physical and OOB** | Normal power; cabling matches the plan (LLDP/PTM); the BMC is reachable on the management network |
| 2 | **Provisioning** | BCM: nodes discovered; the right category and software image; nodes boot and are in sync |
| 3 | **Ethernet** | The BGP unnumbered underlay and BFD are up; ECMP is active; MTU is consistent; EVPN/VNI per tenant; **a negative isolation test** |
| 4 | **InfiniBand** | SM master (UFM HA); complete LID/LFT; a clean ibdiagnet (speed/width, counters); a partition per tenant |
| 5 | **Storage** | Read/write throughput from all nodes; a test checkpoint succeeds |
| 6 | **GPU** | `dcgmi diag`; `nvidia-smi topo`; MIG as planned; a NIC benchmark (`ib_write_bw`) near line rate with correct NUMA |
| 7 | **Orchestration** | Slurm/K8s working; the GPU and Network Operators; tenant quotas and namespaces |
| 8 | **Security** | RBAC, audit, zero trust, a separate control plane |
| 9 | **Application** | A multi-node NCCL all-reduce job meets the bus bandwidth target |

**An order that must not be reversed**: the physical layer and the network must be healthy **before** you blame the application; the NIC benchmark **before** NCCL; NCCL **before** a production job. Every layer depends on the one below it: running NCCL over a link that has not been tested only produces numbers that are hard to interpret.

```diagram
   physical/OOB -> provisioning -> Ethernet -> InfiniBand -> storage -> GPU -> orchestration -> security -> application
       ^                                                                                               |
       +----------------------- findings in an upper layer are always traced downward -----------------+
```

## Map to the material

| Layer | Units that prepare you |
|---|---|
| 1 | Day 3 Unit 2 (LLDP and PTM), Day 1 Unit 2 (OOB) |
| 2 | Day 5 Units 1, 2, and 6 (BCM) |
| 3 | Days 3 and 4 (Cumulus, BGP, EVPN), Deep dive 3 and 4 |
| 4 | Day 2 (InfiniBand, ibdiagnet, UFM, PKey) |
| 5 | Day 1 Unit 3 (storage) |
| 6 | Day 1 Units 4 and 5 (MIG, DCGM), Day 5 Unit 7 (performance) |
| 7 | Day 5 Unit 5 (Kubernetes and operators) |
| 8 | Deep dive 5, Day 2 Unit 5 |
| 9 | Deep dive 2 (NCCL) |

## The final exam and the practice exam

- **The final exam (UC-100)**: 20 cross-topic questions. Answer **without looking at the solution**, then check. Scoring: **16 correct or more = ready**; **12 to 15** = repeat the use cases in the areas you got wrong; **below 12** = repeat from the earlier level.
- **The practice exam** (the *Practice exam* menu): questions are drawn at random from the quizzes of all units, the answers are revealed at the end, and the score is broken down per module so the weak modules are visible. Repeat until you are consistently above 70% in every module.
- **Unit quizzes**: repeat the units listed under *To review* on the Progress page.

> [!EXAM] Suggested study plan
> Finish the Day 1 to 5 units in order (theory, practice, quiz), do the two capstones, then the practice exam. Reread the units in the module with the lowest score. The questions here are **self-made practice material**, not actual certification questions.

> [!LAB] In this lab
> The **Ethernet capstone** and the **InfiniBand capstone** can be run and verified automatically. The **cluster capstone** and the **final exam** are theory exercises with answer keys (UC-099 and UC-100).

## Common mistakes

- **Skipping the lower layers** (running NCCL directly) and blaming the application when the numbers are bad.
- **Considering a lab done once the configuration is applied**, instead of once verification passes.
- **Leaving out negative tests** in isolation validation.
- **Looking at the capstone solution too soon**, so there is no learning from mistakes.
- **Ignoring modules with low scores** on the practice exam.

## Summary

- Three capstones: Ethernet (a rail fabric from scratch), InfiniBand (a daily runbook), and cluster (an end-to-end checklist).
- Nine validation layers from the physical layer to the application, each with a measurable pass criterion.
- The key order: a healthy network, the NIC benchmark, NCCL, and only then production jobs.
- The final exam: 16 correct or more = ready.
- Use the practice exam and the Progress page to find the weak modules.

## Quiz

1. A multi-node NCCL job produces a busbw far below the target. What should you do first?
   - [ ] Change the batch size and learning rate of the training job :: That is application tuning, not fabric diagnosis.
   - [ ] Add more GPUs to the multi-node job :: It does not fix a network bottleneck.
   - [ ] Switch NCCL and the driver to the latest release :: Too early without checking the lower layers.
   - [x] Trace downward: the NIC benchmark, link health, then NUMA :: Correct. Trace downward: the NIC benchmark (`ib_write_bw`), link health (ibdiagnet or counters), and NUMA, before blaming the application; the lower layers must be proven healthy first.

2. Which sequence is the correct order during validation?
   - [x] The NIC benchmark, then NCCL, then the production job :: Correct. Each stage depends on the previous one.
   - [ ] The production job, then NCCL, then the NIC benchmark :: Risky; the production job runs last.
   - [ ] NCCL, then the NIC benchmark, then the production job :: Reversed; the NIC benchmark comes first.
   - [ ] Orchestration first, and only then check that the network is healthy :: Orchestration rides on a network that has already been proven healthy.

3. On the 20-question final exam you got 13 right. What follow-up is suggested?
   - [ ] Repeat all the material from Day 1 to Day 5 :: That is for scores below 12.
   - [ ] Ignore the result and retake the exam as soon as possible :: The exam result is itself a study guide.
   - [x] Repeat the use cases in the areas you got wrong, then retest :: Correct. A score of 12 to 15 means the weak areas need repeating.
   - [ ] Declare yourself ready with no additional practice :: The readiness threshold is 16 or more.

4. Why must validation of tenant isolation include negative tests?
   - [ ] Because positive tests are too hard to automate :: Positive tests are easy, but they do not prove isolation.
   - [ ] Because negative tests are always faster to run :: That is not the main reason.
   - [x] Isolation is proven when A cannot reach tenant B :: Correct. Isolation is only proven when tenant A cannot reach tenant B, not just when A reaches A; a negative test is the evidence of isolation.
   - [ ] Because BGP requires a negative test on every session :: BGP does not require such a test.
