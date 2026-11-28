# Study map: course units, use cases, and labs

The course in the UI (**NCP Academy**, `make ui`) has 6 modules and 42 units. Every unit has three steps: **Theory**, **Practice**, and **Quiz**. The tables below are generated from the unit data (`python3 academy/loader.py --study-map`), so they always match the course content.

- **Day 1 to 5** follow the order of the NCP training sessions (7 sessions x 4 hours according to the NCP Administration Training outline). The lesson text is written in our own words; the sources are only referenced by unit number.
- **Deep dive** holds topics beyond the NCP slides (ECN/PFC/DCQCN, NCCL, rail fabrics, resilience, multi-tenancy, the capstone) that are needed to operate an AI network.
- A **use case** is a numbered exercise (UC-xxx) from the 116 use cases in `curriculum/`; every use case is mapped to at least one unit (validated by `make content`).
- A **guided practice** is a step-by-step guide in `labs/<name>/README.md`.

### Day 1: GPU foundations and the NCP HGX architecture

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `d1-u1` | Introduction to GPU computing | Day 1 · Unit 1 (Introduction to GPU Computing) | 002 | - | 35 |
| `d1-u2` | The NCP HGX reference architecture | Day 1 · Unit 2 (NCP HGX Overview) | 001, 019, 020, 069, 075, 091 | - | 40 |
| `d1-u3` | Storage for AI infrastructure | Day 1 · Unit 3 (Storage for AI Infrastructure) and Lab Practice 1 | 014, 015 | - | 30 |
| `d1-u4` | Multi-Instance GPU (MIG) | Day 1 · Unit 4 (Multi-Instance GPU) and Lab Practice 3 | 016, 041, 070 | - | 30 |
| `d1-u5` | Monitoring and testing GPUs: DCGM, performance tests, NGC containers | Day 1 · Lab Practice 2, 4, 5 and the session 1-2 outline (DCGM, NGC, performance tests) | 042, 044 | - | 35 |

### Day 2: InfiniBand: the East-West compute fabric

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `d2-u1` | Introduction to InfiniBand | Day 2 · Unit 1 (Introduction to InfiniBand) | - | - | 35 |
| `d2-u2` | InfiniBand architecture and management | Day 2 · Unit 2 (InfiniBand Architecture and Management) | 011, 013, 037, 038, 064, 065 | - | 45 |
| `d2-u3` | ibdiagnet and fabric diagnosis | Day 2 · Unit 3 (ibdiagnet) | 040, 066, 068, 095 | - | 40 |
| `d2-u4` | UFM: Unified Fabric Manager | Day 2 · Unit 4 (UFM) | 067, 071, 072 | - | 35 |
| `d2-u5` | InfiniBand security: PKey partitions, M_Key, and SM_Key | Day 2 · Unit 5 (NCP InfiniBand Security / Partitions) | 073, 074 | - | 45 |
| `d2-u6` | Hands-on InfiniBand: identification, link status, the SM, and routing | Day 2 · Hands-on InfiniBand (Practice 1-5) | 012, 036, 039 | - | 40 |

### Day 3: Cumulus Linux and NVUE: Layer 2

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `d3-u1` | Cumulus Linux: overview and architecture | Day 3 · Unit 1 (Cumulus Linux Overview) | - | - | 35 |
| `d3-u2` | Cumulus Linux: installation, first access, licensing, LLDP and PTM | Day 3 · Unit 2 (Cumulus Linux Initial Setup) | 004 | - | 35 |
| `d3-u3` | NVUE: the configuration cycle, revisions, and history | Day 3 · Unit 3 (NVUE, NVIDIA User Experience) | 003, 007, 008, 009 | `p01-first-steps` | 45 |
| `d3-u4` | Interface configuration, the management VRF, and breakout | Day 3 · Unit 4 (Interface Configuration and Management) | 004, 005, 006 | `p02-basic-switch` | 40 |
| `d3-u5` | Ethernet bridging and the VLAN-aware bridge | Day 3 · Unit 5 (Ethernet Bridging - VLANs) | 021, 022, 030 | `p03-vlans-trunking` | 45 |
| `d3-u6` | Bonds and link aggregation (LACP) | Day 3 · Unit 6 (Bonds - Link Aggregation) | 025, 026, 027 | `p04b-bond-lacp` | 35 |
| `d3-u7` | Spanning Tree (STP and RSTP) | Day 3 · Unit 7 (STP) | 023, 024 | `p03-vlans-trunking` | 35 |
| `d3-u8` | MLAG: multi-chassis link aggregation | Day 3 · Unit 8 (MLAG) | - | - | 40 |

### Day 4: Layer 3 and overlays: BGP, VXLAN, EVPN

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `d4-u1` | Default gateway: SVI, VRR, and VRF | Day 4 · Unit 9 (SVI, VRR and VRF) | 028, 029, 057 | `p04-vrr` | 40 |
| `d4-u2` | FRRouting: the routing protocol stack | Day 4 · Unit 10 (FRR Protocol Stack) | 010, 031 | - | 30 |
| `d4-u3` | BGP: concepts, attributes, and path selection | Day 4 · Unit 11 (BGP Overview) | 050 | - | 35 |
| `d4-u4` | BGP in the data center: ASN design, convergence, and configuration | Day 4 · Unit 12 (BGP in the Data Center) | 034, 035, 046, 047, 048, 049, 052 | - | 45 |
| `d4-u5` | BGP unnumbered | Day 4 · Unit 13 (BGP Unnumbered) | 032, 033, 051 | `p05-bgp-unnumbered` | 40 |
| `d4-u6` | Network virtualization with VXLAN | Day 4 · Unit 14 (Network Virtualization with VXLAN) | 053, 058, 059 | - | 40 |
| `d4-u7` | EVPN: the BGP-based VXLAN control plane | Day 4 · Unit 15 (EVPN) | 054, 055, 056, 081 | `p06-vxlan-evpn` | 45 |
| `d4-u8` | VXLAN routing: centralized, asymmetric, symmetric | Day 4 · Unit 16 (VXLAN Routing) | 083 | - | 35 |
| `d4-u9` | Configuring VXLAN symmetric routing (L3VNI) | Day 4 · Unit 17 (Configuring VXLAN Symmetric Routing) | 082 | `p07-symmetric-routing` | 45 |
| `d4-u10` | Cumulus hands-on map: Practice 1 to 7 | Day 4 · Hands-on guide Cumulus Linux (Practice 1-7) | - | `p01-first-steps`, `p02-basic-switch`, `p03-vlans-trunking`, `p04-vrr`, `p04b-bond-lacp`, `p05-bgp-unnumbered`, `p06-vxlan-evpn`, `p07-symmetric-routing` | 30 |

### Day 5: Base Command Manager, Kubernetes, and performance

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `d5-u1` | Base Command Manager: overview and concepts | Day 5 · Unit 1 (Base Command Manager Overview) | 017 | - | 45 |
| `d5-u2` | BCM: nodes, categories, and software images | Day 5 · Unit 2 (Base Command Manager Nodes and Software Images) and Lab Practice 1-3 | 043, 084 | - | 45 |
| `d5-u3` | BCM: monitoring, health checks, and job metrics | Day 5 · Unit 3 (Base Command Manager Monitoring) | 085 | - | 40 |
| `d5-u4` | BCM: user and group management, and external LDAP | Day 5 · Unit 4 (Base Command Manager User Management) | 086 | - | 30 |
| `d5-u5` | Kubernetes and the GPU/Network operators | Day 5 · Unit 5.2 (Kubernetes Overview) | 018, 019, 087, 088, 089 | - | 45 |
| `d5-u6` | BCM hands-on map: Practice 0 to 6 | Day 5 · Hands-on BCM (Practice 0-6) | 043, 084, 085, 086, 089 | - | 35 |
| `d5-u7` | Basic performance testing: line rate, tuning, and debugging | Day 5 · NCP Basic Performance Training | 045, 090, 079, 096 | - | 45 |

### Deep dive: AI networking deep dive (beyond the NCP slides)

| Unit | Title | Source | Use cases | Guided practice | Min |
|---|---|---|---|---|---|
| `x-u1` | Lossless networking for RoCE: ECN, PFC, and DCQCN | Supplement (not from the NCP slides): general knowledge and public standards | 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111 | - | 50 |
| `x-u2` | Collective communication: all-reduce and NCCL | Supplement (not from the NCP slides): general knowledge and public NCCL documentation | 112, 113, 114, 115, 116 | - | 40 |
| `x-u3` | Rail-optimized fabric: hops, policy routing, ECMP, and capacity | Supplement (a deeper look at Day 1 Unit 2): general knowledge of fat tree design | 060, 061, 062, 063, 069, 091 | - | 40 |
| `x-u4` | Fabric resilience: failure domains, blast radius, and failover | Supplement (a deeper look at Day 4): general knowledge of resilience design | 076, 077, 078, 079 | - | 35 |
| `x-u5` | Cross-layer multi-tenancy and an incident handling method | Supplement (a recap of Days 1, 2, 4, and 5): general operational method | 080, 092, 093, 094 | - | 45 |
| `x-u6` | Capstone and final exam: from rack to running job | Supplement (a recap of all of Days 1-5) | 097, 098, 099, 100 | - | 60 |

## What cannot run on a laptop

The units still contain theory and quizzes; the exercises are calculations or drills with answer keys.

| Topic | Reason |
|---|---|
| GPUs, MIG, DCGM, NGC containers, DDN storage (Day 1) | there is no GPU or storage cluster on a laptop |
| `ibdiagnet`, UFM (Day 2) | proprietary tools and appliances; the simulator only imitates subnet management (SM, LID, LFT, counters), so `iblinkinfo` and `perfquery` provide part of their function |
| Real RDMA (`ib_write_bw`), PKey enforcement | the simulator does not run the RDMA data path |
| MLAG (Day 3) | needs `clagd` and an ASIC; the commands are in [nvue-cheatsheet.md](nvue-cheatsheet.md) |
| VRF and symmetric routing (UC-082, UC-083, Practice 07) | needs a kernel with VRF support; not available on Docker Desktop (see [runtime.md](runtime.md)) |
| PFC and DCQCN | veth has no DCB; both are Python models (real ECN through `tc red ecn`) |
| BCM, Kubernetes, Slurm (Day 5) | need a real cluster; the exercises are `cmsh` drills, manifests, and calculations |

> The GB200 deck that was once attached is almost entirely images, so its text could not be read automatically; there is no lab or unit for GB200 here.
