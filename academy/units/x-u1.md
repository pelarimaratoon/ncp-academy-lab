---
id: x-u1
module: x
order: 1
title: "Lossless networking for RoCE: ECN, PFC, and DCQCN"
summary: Why RoCE needs a nearly lossless network, how ECN, PFC, headroom, and DCQCN work, the risks of PFC (HOL blocking, storms), and how to design a safe combination.
source: "Supplement (not from the NCP slides): general knowledge and public standards"
minutes: 50
level: 5
objectives:
  - Explain why RoCEv2 is sensitive to packet loss.
  - Explain ECN marking with a RED threshold and the role of the CNP in DCQCN.
  - Explain per-priority PFC and calculate the minimum headroom.
  - Explain the risks of PFC: head-of-line blocking, PFC storms, and deadlock.
  - Design a combination of ECN, PFC, and load balancing for an AI training fabric.
prereq: [d4-u4]
practice: [101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111]
tags: [roce, pfc, ecn, dcqcn, lossless, headroom, congestion]
---
## Why it matters

> [!NOTE] Outside the training slides
> The NCP slides you have **do not cover** PFC, ECN, or DCQCN. This unit is included because the topic is at the core of operating an Ethernet fabric for AI (RoCEv2), and its exercises already exist in this lab. The content follows public standards and literature; configuration values depend on the vendor and version, so **verify against your platform's documentation** before using them.

An Ethernet fabric for AI training carries **RoCEv2**: the InfiniBand RDMA transport inside UDP/IP (destination port 4791). Unlike TCP, RDMA does not tolerate packet loss: one lost packet triggers an expensive retransmission and stalls the flow. In an *incast* (many GPUs sending to one destination) a switch queue fills easily. That is why a RoCE fabric is designed so that **almost no packets are dropped** (lossless), with several mechanisms working in layers.

## Three layers of defense

| Layer | Mechanism | Role |
|---|---|---|
| 1 | **ECN + DCQCN** (end-to-end rate control) | The first choice: keeps queues short |
| 2 | **PFC** (hop-by-hop per-priority pause) | A lossless safety net on the RDMA priority only |
| 3 | **Load balancing** (adaptive routing, packet spraying) | Reduces hot spots so local congestion drops |

## ECN and DCQCN

**ECN** (Explicit Congestion Notification) uses two bits in the IP header: *Not-ECT*, *ECT*, and **CE** (Congestion Experienced). Instead of dropping packets when the queue grows, the switch **marks them CE**.

The switch uses RED-like queue thresholds:

```text
queue < Kmin               : do not mark
Kmin <= queue < Kmax       : mark with a probability that rises linearly up to Pmax
queue >= Kmax              : mark (practically 100% of) the packets
p = Pmax x (queue - Kmin) / (Kmax - Kmin)
example: Kmin 30,000 B, Kmax 90,000 B, Pmax 0.02, queue 60,000 B  ->  p = 0.02 x 30,000/60,000 = 1%
```

The receiver (NIC) that sees a CE-marked packet sends a **CNP** (Congestion Notification Packet) back to the sender. The sending NIC **reduces the rate** of that flow, then recovers it gradually with a timer. This chain is called **DCQCN** (Data Center Quantized Congestion Notification). It has three roles: the *congestion point* (the switch that marks), the *notification point* (the receiving NIC that sends the CNP), and the *reaction point* (the sending NIC that adjusts the rate). The result is that the rates of several senders converge to a fair share and the queue stays short (UC-109, UC-110).

**Tuning the thresholds**: low thresholds (small Kmin and Kmax) keep queues short and latency low but cut the rate more often; high thresholds let the queue grow long before reacting, so the risk of PFC rises (UC-104, UC-110).

## PFC (Priority Flow Control)

**PFC** (IEEE 802.1Qbb) is a per-**priority** pause (8 classes, PCP 0 to 7), not a pause of the whole link. When the buffer of a priority passes the **XOFF** threshold, the switch sends a PFC frame to the upstream neighbor to stop that priority; when it drops below **XON**, traffic resumes. That way packets are not dropped (lossless).

Mapping: RDMA traffic is given a particular **DSCP** in IP; the switch maps the DSCP to a **priority** and a **traffic class** (queue). In common deployments, RDMA uses one lossless priority (priority 3 is a common example) and the CNP is given a separate high priority; the exact values differ per deployment, so make them the same on the **host and all switches** (UC-106).

### Headroom

After a PFC frame is sent, data already in flight still arrives. The **headroom** buffer must absorb it:

```text
headroom = 2 x MTU  +  2 x (cable length x 5 ns/m x link rate)  +  (PFC response time x link rate)
example 400G (50 GB/s), MTU 4096, 100 m cable, 1 us response:
  = 8,192 + 2 x (100 x 5e-9 x 50e9 = 25,000) + (1e-6 x 50e9 = 50,000)
  = 8,192 + 50,000 + 50,000 = 108,192 bytes per port per lossless priority
```

On 64 ports with two lossless priorities, that is more than 13 MB for headroom alone (UC-105). Because switch buffers are limited, the number of lossless priorities should be as small as possible.

### PFC risks

| Risk | Description | Mitigation |
|---|---|---|
| **Head-of-line blocking** | A victim flow that shares a priority with an aggressor flow is stopped too | Separate the traffic classes; limit PFC to the RDMA priority only (UC-108) |
| **PFC storm** | A stuck receiver keeps sending pauses, so the pauses spread upstream and paralyze many paths | A **PFC watchdog** that disables the pause if it lasts too long; watch the pause counters |
| **Deadlock** | Cyclic buffer dependencies between switches wait on each other | Avoid loops in a lossless topology; design cycle-free routing; use a watchdog |

## Designing a safe combination

- **ECN + DCQCN as the primary control**; PFC only as a safety net on the RoCE priority.
- Make sure the **PFC XOFF threshold is above the ECN threshold**, so ECN reacts first and PFC rarely triggers.
- Calculate the **headroom per port** and make sure the buffer is sufficient.
- Reduce hot spots with **load balancing** (UC-063 and Unit 3).
- Operations: enable the PFC watchdog; monitor the pause, ECN-marked, and CNP counters; separate traffic classes; be consistent on every device.

```bash
# a common shape of checks on a Cumulus switch (the exact commands depend on the version)
nv show qos roce                     # the active RoCE profile (if available in your version)
ethtool -S swp1 | grep -i -E "pause|ecn|prio"     # pause and marking counters per port
```

> [!ANALOGY] For classic network engineers
> ECN is like RED/WRED with an explicit notification, and DCQCN is like a DCTCP-style TCP rate controller but in the NIC. PFC is like 802.3x `flow-control` but per CoS class: useful as an emergency brake, dangerous if used as the primary control.

> [!LAB] In this lab
> **Real ECN**: congestion without ECN (packets dropped, UC-102), with ECN (marking replaces drops, UC-103), and threshold tuning (UC-104) use `tc red ecn` on Linux links. **PFC and DCQCN are Python models** because `veth` does not support DCB: lossless vs lossy (UC-107), HOL blocking (UC-108), DCQCN convergence (UC-109), and ECN threshold vs queue depth (UC-110) show the behavior, not hardware numbers. Calculations: ECN probability (UC-101) and headroom (UC-105). The configuration drill (UC-106) and the design exercise (UC-111) are guided exercises.

## Common mistakes

- **Relying on PFC alone.** Symptom: storms, HOL blocking, and deadlock. Fix: ECN/DCQCN first, PFC as a safety net.
- **Enabling PFC on all priorities.** It uses up buffer and enlarges the impact of a storm.
- **An inconsistent DSCP, priority, or threshold** between hosts and switches. Symptom: some traffic is not lossless or not marked.
- **An ECN threshold higher than the PFC XOFF**, so PFC triggers before ECN.
- **Not calculating headroom** on long or fast links, so packets are still dropped.
- **Testing with ordinary TCP** and assuming the RoCE configuration is right.

## Summary

- RoCEv2 needs a nearly lossless network; one lost packet causes a stall.
- ECN marks CE for queues between Kmin and Kmax; the receiving NIC sends a CNP; DCQCN lowers the sender's rate.
- PFC (802.1Qbb) pauses per priority; headroom = 2 x MTU + 2 x propagation x rate + response x rate.
- PFC risks: HOL blocking, storms, and deadlock; use a watchdog and separate classes.
- Design: ECN/DCQCN primary, PFC as a safety net, XOFF above the ECN threshold.

## Quiz

1. Why does RoCEv2 need a network that almost never drops packets?
   - [ ] Because RoCE uses TCP, which is very sensitive to loss :: RoCEv2 runs over UDP, not TCP.
   - [ ] Because switches are forbidden from using buffers at all :: Buffers are used; the goal is to avoid drops.
   - [x] A lost packet triggers an expensive retransmission that stalls RDMA :: Correct. Packet loss triggers an expensive retransmission and stalls the RDMA flow, unlike loss-tolerant applications; that is why the fabric is designed to be lossless or nearly lossless.
   - [ ] Because RoCE only runs on 400G links :: Link speed is not the reason.

2. A port's queue is 60,000 bytes, Kmin is 30,000, Kmax is 90,000, and Pmax is 2%. What is the probability the switch marks a packet CE?
   - [ ] 2% :: That is Pmax, reached only exactly at Kmax.
   - [ ] 100% :: 100% marking happens for queues above Kmax.
   - [x] 1% :: Correct. p = 0.02 x (60,000-30,000)/(90,000-30,000) = 0.01.
   - [ ] 0% :: The queue is already above Kmin, so marking has begun.

3. A storage target is stuck and keeps sending pauses, so many paths stop. What is this condition called and what is the main mitigation?
   - [ ] An MTU black hole; make the MTU the same on all hops along the path :: That is a packet size problem.
   - [x] A PFC storm; enable the watchdog and limit PFC to the RDMA priority :: Correct. The watchdog cuts off a prolonged pause.
   - [ ] ECMP polarization; change the hash to include ports :: That is a load distribution problem.
   - [ ] A BGP flap; lower the keepalive and hold timers on all leaves :: Not related to pauses.

4. In a correct design, which should react first when a queue grows?
   - [x] ECN (the ECN threshold is below the PFC XOFF threshold) :: Correct. ECN and DCQCN keep the queue short so PFC rarely triggers.
   - [ ] Both at once at exactly the same threshold :: The same threshold makes PFC trigger often.
   - [ ] PFC, because it reacts faster than ECN :: PFC should only work when ECN is not enough.
   - [ ] Neither; packets are dropped immediately :: That is exactly what we want to avoid.

5. You calculate the 400G headroom with a 100 m cable. Which component is most tied to the cable length?
   - [x] 2 x propagation x link rate (data still on the cable) :: Correct. It is the data still on the cable when the pause is sent; the longer the cable and the faster the link, the larger the headroom.
   - [ ] The number of switch ports in use on that leaf :: The port count affects total memory, not the per-port headroom.
   - [ ] The PFC response time times the link rate (device processing) :: That is device processing time, not cable length.
   - [ ] 2 x MTU (two maximum-size frames in flight) :: That is the size of two maximum frames and does not depend on the cable.
