---
id: x-u3
module: x
order: 3
title: "Rail-optimized fabric: hops, policy routing, ECMP, and capacity"
summary: Rail-optimized design on an Ethernet fabric (rail-local vs cross-rail), policy routing on multi-NIC servers, ECMP polarization, and fat tree capacity calculations for sizing a fabric.
source: "Supplement (a deeper look at Day 1 Unit 2): general knowledge of fat tree design"
minutes: 40
level: 4
objectives:
  - Explain rail-local paths (one leaf hop) and cross-rail paths (leaf-spine-leaf) and their hop counts.
  - Explain why multi-NIC servers need policy routing by source address.
  - Explain ECMP polarization with large flows and how to fix it.
  - Calculate the capacity of a two-tier fat tree and determine the number of leaves and spines.
  - Connect the calculations to the NCP reference scale.
prereq: [d1-u2, d4-u4]
practice: [60, 61, 62, 63, 69, 91]
tags: [rail-optimized, fat-tree, ecmp, policy-routing, capacity, design]
---
## Why it matters

> [!NOTE] A deeper look, not new slides
> The rail-optimized concept and the reference scale come from Day 1 Unit 2. This unit deepens them with practice on an Ethernet fabric in the lab (the `uc1` topology) and with capacity calculations, so you can **design and verify** a fabric, not just recognize the terms.

A fabric that is wrongly sized or wrongly cabled is only felt once training runs: one rail is full while another is empty, or large flows pile up on one uplink. This unit gives you ways to verify hops, traffic distribution, and capacity before the real load arrives.

## Rails on an Ethernet fabric

In the `uc1` lab: 4 GPU servers, each with 4 NICs; **NIC N of every server connects to rail leaf N**; all leaves connect to 2 spines (BGP unnumbered with BFD).

```diagram
        spine1                 spine2
        /  |  \  \            /  |  \  \
   leaf1 leaf2 leaf3 leaf4      (rails 1..4)
     |     |     |     |
   NIC1  NIC2  NIC3  NIC4   <- on every GPU server (gpu1..gpu4)
```

- **Rail-local** (NIC N of server A to NIC N of server B): through **one leaf**, so **1 leaf hop**.
- **Cross-rail** (NIC 1 to NIC 2): leaf, spine, leaf: **3 hops** (UC-061).

Collective patterns such as the NCCL ring map communication mainly **along the same rail**, so most traffic never touches the spines. Verify the hops with `traceroute` and the TTL numbers, and verify the underlay is fully up (4 leaves, 2 spines, BGP and BFD sessions) before testing load (UC-060).

## Policy routing on multi-NIC servers

A server with four NICs on different subnets but **one routing table** will reply through the wrong NIC: there is only one default route, while the answer must leave through the NIC the request came in on. The solution is **policy routing**: a routing table per NIC and `ip rule` rules based on the source address.

```bash
# per rail r on server s (an example pattern from the lab)
sysctl -qw net.ipv4.conf.all.rp_filter=0                   # allow the deliberate asymmetry
ip addr add 10.$r.$s.1/31 dev eth$r ; ip link set eth$r mtu 9000 up
ip route add default via 10.$r.$s.0 dev eth$r table 10$r  # the rail table's default route
ip rule add from 10.$r.$s.1 lookup 10$r                    # packets sourced from this address use the rail table
```

Without it, traffic "leaks" through the wrong rail, violating the rail-optimized pattern (UC-062). In addition, a strict `rp_filter` can drop packets that arrive on an interface that is not the best return path.

## ECMP polarization

ECMP picks a path with a **hash** over header fields. When there are only a few large flows (*elephant flows*) and the hash uses the same fields for all of them, **several flows pile up on one uplink** while the other uplinks sit idle (polarization).

| Hash | Behavior |
|---|---|
| **L3** (source and destination IP) | All flows between the same two servers land on one path |
| **L4** (plus ports) | Different flows (different ports) spread out more evenly |

In the lab, 16 flows between two servers are measured with an L3 hash versus an L4 hash (UC-063). Fixes: use a hash that includes the port, increase the number of flows (entropy), and on an AI fabric consider *adaptive routing* or *packet spraying*, which balance per packet or per flowlet (covered in Deep dive Unit 1).

## Fat tree capacity

A two-tier **non-blocking** fat tree with switch radix `k`: every leaf uses half its ports downward and half upward.

```text
downlink ports per leaf = k/2 ; uplink ports per leaf = k/2
maximum number of leaves = k (every spine provides k ports, one per leaf)
maximum endpoints        = k x k/2

k = 64:  64 leaves x 32 downlink ports = 2,048 endpoints     (equivalent to one 2K rail POD per rail)
```

An example of designing a **1,024-GPU compute fabric** with 64-port switches (one NIC per GPU, 8 GPUs per server):

```text
servers = 1024 / 8                       = 128
leaves  = 1024 / 32                      = 32      (32 downlink ports per leaf)
spines  = (32 leaves x 32 uplinks) / 64  = 16
note: a rail-optimized design splits the leaves per rail: 32 leaves = 8 rails x 4 leaves per rail
```

The NCP reference scale: one 2K rail POD holds 2,048 GPUs, and eight PODs through the core give 8 x 2,048 = **16,384 GPUs** (Day 1 Unit 2).

> [!ANALOGY] For classic network engineers
> A non-blocking fat tree is the same as a 1:1 Clos design in an ordinary DC network. What differs for AI: synchronous, large traffic patterns make ECMP polarization and oversubscription far more noticeable than with web workloads.

> [!LAB] In this lab
> Real exercises on the `uc1` topology: **the rail underlay fully up** (UC-060), **rail-local vs cross-rail hops** (UC-061), and **multi-NIC policy routing** (UC-062); on the `bootcamp` topology: **ECMP polarization** (UC-063). Calculations: **fat tree capacity** (UC-069) and **a 1,024-GPU design** (UC-091). Run the `uc1` lab with `make uc UC=1 A=up` or the Start button in the practice.

## Common mistakes

- **Counting ports without separating up and down.** Non-blocking needs uplink ports equal to downlink ports.
- **Incomplete policy routing** (a rule without a table, or a strict `rp_filter`), so replies leave on the wrong NIC.
- **Assuming collective traffic spreads out evenly by itself.** Check the actual distribution per uplink.
- **Equating "number of GPUs" with "number of nodes".** The basic unit of an endpoint is the NIC (one per GPU).
- **Not checking the full underlay** before blaming the application.

## Summary

- Rail-local: 1 leaf hop; cross-rail: 3 hops (leaf-spine-leaf).
- Multi-NIC servers need policy routing by source address and a suitable `rp_filter`.
- ECMP polarization shows up with a few large flows and the same hash; use an L4 hash, entropy, or adaptive routing.
- A two-tier non-blocking fat tree: maximum endpoints = k x k/2 (64 ports: 2,048).
- A 1,024-GPU design: 128 servers, 32 leaves, 16 spines (with 64-port switches).

## Quiz

1. In a two-tier rail-optimized fabric, how many switch hops are there between NIC 1 of server A and NIC 2 of server B?
   - [x] 3 hops: rail 1 leaf, spine, rail 2 leaf :: Correct. Cross-rail traffic goes through a spine.
   - [ ] 0 hops: the servers are directly connected :: The servers are not directly connected.
   - [ ] 5 hops: leaf, spine, core, spine, leaf :: A two-tier design does not need five hops.
   - [ ] 1 hop: only through the rail 1 leaf :: One hop is only for the same rail.

2. A server with four NICs has one routing table. A request comes in through NIC 3 but the reply leaves through NIC 1. What is the right fix?
   - [ ] Change the MTU of all NICs to 9000 bytes :: MTU does not affect the choice of return path.
   - [ ] Turn off three NICs and use just one NIC for all traffic :: That throws away rail capacity.
   - [ ] Add a new VLAN for each NIC on the server :: That does not fix routing asymmetry.
   - [x] Policy routing: a table per NIC and `ip rule from <address>` :: Correct. Policy routing means a table per NIC and `ip rule from <NIC address> lookup <table>`, so replies follow their source address.

3. Sixteen flows between two servers always land on one uplink with an L3 hash. What is the most relevant fix?
   - [ ] Lower the MTU of all links to 1500 bytes so the hash changes :: It does not affect the hash.
   - [x] A hash that includes the port (L4), or adaptive routing :: Correct. With the port in the hash, different flows spread across different uplinks; more entropy or adaptive routing also helps.
   - [ ] Turn off BFD on all BGP sessions in the fabric :: BFD is not related to hashing.
   - [ ] Move both servers to a different VLAN :: It does not change the L3 ECMP hash.

4. A two-tier non-blocking fat tree uses 64-port switches. What is the maximum number of endpoints?
   - [x] 2,048 :: Correct. 64 leaves x 32 downlink ports = 2,048.
   - [ ] 64 :: That is the number of ports on one switch.
   - [ ] 4,096 :: That would be the case if all leaf ports faced down, which is not non-blocking.
   - [ ] 1,024 :: Too small for 64 leaves x 32 downlink ports.

5. You are designing a 1,024-GPU compute fabric (8 GPUs per server) with 64-port switches. How many spines are needed with 32 leaves of 32 uplinks each?
   - [x] 16 :: Correct. 32 x 32 = 1,024 uplink ports / 64 ports per spine = 16.
   - [ ] 8 :: Fewer than the port requirement.
   - [ ] 64 :: More than needed.
   - [ ] 32 :: That is the number of leaves, not spines.
