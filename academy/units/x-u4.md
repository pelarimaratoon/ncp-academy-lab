---
id: x-u4
module: x
order: 4
title: "Fabric resilience: failure domains, blast radius, and failover"
summary: Measuring the impact of uplink, spine, and rail leaf failures, the role of BFD in recovery time, end-to-end MTU consistency, and how to design small failure domains.
source: "Supplement (a deeper look at Day 4): general knowledge of resilience design"
minutes: 35
level: 4
objectives:
  - Explain failure domains and blast radius in a rail-optimized fabric.
  - Measure the outage when an uplink is cut and relate it to BFD and BGP timers.
  - Explain the impact of a single spine failure and a single rail leaf failure.
  - Verify that an MTU of 9000 is consistent along the whole path.
  - Design spare capacity and a failure testing procedure.
prereq: [x-u3, d4-u4]
practice: [76, 77, 78, 79]
tags: [resilience, bfd, blast-radius, failover, mtu, failure-domain]
---
## Why it matters

> [!NOTE] A deeper look, not new slides
> This material combines BGP/BFD from Day 4 with the rail topology from Day 1 Unit 2 into measurable **failure testing**. The numbers you see in the lab are lab behavior, not a guarantee for production hardware.

In a cluster with thousands of links, failure is a **routine event**, not an exception. The questions that decide design quality: *how much is affected (the blast radius), for how long (the recovery time), and does the job survive?* The only way to answer with confidence is to **test failures deliberately**.

## Failure domains and blast radius

A **failure domain** is a set of components that fail together. The **blast radius** is how much of the workload is affected when that domain fails.

| Failure | Impact on a rail-optimized design | Lesson |
|---|---|---|
| **One leaf uplink** | That rail's traffic moves to another uplink (ECMP); the leaf's capacity drops | Recovers if there are multiple paths and fast detection |
| **One spine** | All rails stay connected through the other spine; fabric capacity drops (with 2 spines, by half) | Needs spare capacity (N+1) |
| **One rail leaf** | **Only that rail** is affected (servers lose their NIC N); the other rails are normal | Per-rail separation limits the blast radius; jobs using that rail are disrupted |
| **One server** | Only the jobs that use that server | In synchronous training the whole job stops too |

Design principle: keep failure domains **small and measurable**, provide **spare capacity**, and make sure failures are **detected quickly**.

## Recovery time and BFD

When an uplink dies, the time until traffic recovers = **detection time** + **routing convergence time**.

| Detection mechanism | Estimate |
|---|---|
| Link-down (the physical signal is lost) | Very fast; the BGP session drops immediately |
| **BFD** | Tens to hundreds of milliseconds (depending on the interval and multiplier) |
| Data center BGP timers (hold 9 seconds) | Up to about 9 seconds if the link is still up but the process is dead |
| Traditional BGP timers (hold 180 seconds) | Up to 3 minutes |

A BFD example: an interval of 300 ms with a multiplier of 3 detects in about 900 ms; a more aggressive interval is faster but raises the risk of false flaps. After detection, BGP withdraws the routes and ECMP uses the remaining paths (UC-076 measures the outage by cutting an active uplink while traffic is running).

```bash
vtysh -c "show bfd peers brief"          # BFD session status
vtysh -c "show bgp summary"              # BGP sessions and prefix counts
ping -i 0.01 <destination>               # a dense ping to measure how long the loss lasts during a link-cut test
```

## Testing it (procedure)

1. **Baseline**: make sure all sessions are up, ECMP is active, and there is no loss.
2. **Load**: run sustained traffic (a dense ping or iperf) between servers.
3. **Fail** a component in a controlled way (admin-down one uplink, or all the ports of one spine, or all the server ports on one leaf).
4. **Measure**: the loss duration, the convergence, and the remaining capacity.
5. **Restore** and make sure it returns to the baseline with no extra intervention.

In the `uc1` lab: **shut down all the ports of spine1** and make sure all rails stay connected through spine2 (UC-077); **shut down all the server ports on leaf2** and see that only rail 2 is affected (UC-078).

## End-to-end MTU

One hop with a small MTU makes large packets disappear even though small pings pass. AI fabrics use **9000-byte jumbo frames**. Verify from a server across the leaf and spine with a DF-bit ping:

```bash
ping -M do -s 8972 <destination>      # 8972 + 28 bytes of headers = 9000; fails if any hop has a smaller MTU
ip -br link | awk '{print $1, $2}'; ip link show swp1 | grep mtu       # check the MTU of every interface on the path
```

The same configuration must be applied on the **hosts (NICs), leaves, and spines**. UC-079 proves that an MTU of 9000 is consistent across the rail fabric.

> [!ANALOGY] For classic network engineers
> This is the same as failover testing on a redundant WAN design: you do not believe "there are two paths" until you see it recover by itself when one path is cut, complete with timing numbers.

> [!LAB] In this lab
> Runs for real on the `uc1` topology: **measured uplink failover with BFD** (UC-076), **a single spine failure and its blast radius** (UC-077), **a single rail leaf failure** (UC-078), and **9000-byte jumbo frames end to end** (UC-079). The recovery times from the lab are an indication of behavior, not a production target.

## Common mistakes

- **Assuming "there are two paths" means failure-tolerant** without testing and measuring.
- **Relying on the default traditional BGP timers**, so detection is slow; use the DC timers and BFD.
- **No spare capacity.** After one spine fails, the remaining spine is overwhelmed.
- **A different MTU on one hop**, which only shows up under real load.
- **Testing without load**, so you do not see the impact on active flows.
- **Not restoring and comparing with the baseline** after the test.

## Summary

- Small, measurable failure domains limit the blast radius; rail-optimized limits a leaf's impact to one rail.
- Recovery time = detection (link-down, BFD, timers) + convergence; BFD gives the fastest detection.
- Failure test: baseline, load, fail, measure, restore.
- Verify an end-to-end MTU of 9000 with `ping -M do -s 8972`.
- Provide spare capacity (N+1).

## Quiz

1. In a rail-optimized fabric, all the server ports on the rail 2 leaf are shut down. What is the impact?
   - [ ] No impact, because the other rails take over :: The servers lose their rail 2 NIC.
   - [ ] The whole cluster stops because one leaf is down :: The other rails keep running.
   - [x] Only rail 2 traffic is affected; the other rails are normal :: Correct. Per-rail separation limits the blast radius.
   - [ ] The spine automatically takes over the role of the rail 2 leaf :: A spine does not replace the leaf that serves the servers.

2. A link is up but the BGP process on the neighboring switch hangs. With the DC timers (hold 9 seconds), about how long until the session is declared dead without BFD, and what speeds it up?
   - [ ] It is never detected without operator intervention :: The hold timer is bound to expire.
   - [ ] About 1 second with no special configuration at all :: There is no 1-second detection without special settings.
   - [ ] About 180 seconds; nothing speeds it up :: That is the traditional timer, and BFD speeds it up.
   - [x] About 9 seconds; BFD speeds it up to hundreds of milliseconds :: Correct. The hold timer is 9 seconds; BFD shortens detection to tens to hundreds of milliseconds because it detects path failure faster than the hold timer.

3. Why test failures with traffic running?
   - [ ] Because BGP only runs when there is data traffic :: BGP runs without data traffic.
   - [ ] So the routing table is bigger during the test :: Not related to table size.
   - [x] So the loss duration on active flows can be measured :: Correct. The loss duration and the impact on active flows can be measured, not just the session status; testing with no load hides problems.
   - [ ] So BFD is active while the failure test runs :: BFD does not depend on data traffic.

4. `ping -M do -s 8972 <destination>` fails with "message too long", yet an ordinary ping passes. What is the conclusion?
   - [ ] A firewall on the path blocks all ICMP packets :: The ordinary ping passes, so ICMP is not blocked.
   - [ ] The destination is down or not answering pings :: The ordinary ping passes, so the destination is alive.
   - [x] There is a hop on the path with an MTU smaller than 9000 :: Correct. There is a hop with an MTU smaller than 9000 (or the host itself is not yet set to 9000) that needs to be made consistent; 8972 + 28 = 9000, so a failure means a smaller MTU limit exists.
   - [ ] BFD is not yet active on the BGP sessions along the path :: BFD does not affect packet size.

5. After one of two spines dies, fabric capacity is halved. What design practice best addresses this?
   - [ ] Ignore the drop because the rails stay connected :: Connectivity exists, but capacity and performance drop.
   - [x] Provide spare capacity (N+1) and monitor utilization :: Correct. Spare capacity (N+1) and utilization monitoring keep the drop acceptable; the design must account for failure.
   - [ ] Raise the MTU of all fabric links to 9216 bytes to go faster :: MTU does not add capacity.
   - [ ] Turn off ECMP so paths do not jump around :: That actually removes the backup paths.
