# 116 AI Infrastructure use cases

Structured learning from beginner to expert, following the NCP HGX course outline (Day 1-5). The numbering is the suggested study order. The same use cases are taught in the web UI (`make ui`) together with theory units and quizzes.

**Use case types (honest about what is really executed):**

- **RUN** (78): executed in the lab and verified automatically
- **RUNVRF** (2): needs a kernel with VRF (OrbStack/Colima)
- **CALC** (12): computed and verified in Python
- **DRILL** (10): command drill with answer key (not executed)
- **THEORY** (14): concept/design with answer key (not executed)

Last test summary: **90** use cases passed automatic verification out of 92 verifiable ones (RUN/CALC); 2 skipped because they need VRF.

## How to use

1. Open the use cases in order: read the Goal, work through the Steps yourself, then compare with the Solution.
2. For RUN/CALC types run `make curriculum ID=NNN`: the lab is reset, the solution is applied and the automatic checks run. Without `ID` every verifiable use case runs.
3. Lab prerequisites: `make up` (bootcamp), `make ib-up` (InfiniBand), `make uc UC=1 A=up` (rail fabric).
4. Or use the UI: `make ui`, then open the Practice page.

## Level 1 - Beginner

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 001 | [NCP HGX cluster map: components and networks](001-ncp-hgx-cluster-map-components-and-networks.md) | NCP Architecture | THEORY | Day 1 U2 (NCP HGX Overview) | - |
| 002 | [GPU vs CPU and the AI, HPC and graphics use cases](002-gpu-vs-cpu-and-the-ai-hpc-and-graphics-use-cases.md) | GPU Fundamentals | THEORY | Day 1 U1 (Intro to GPU Computing) | - |
| 003 | [Lab orientation: the nv set, diff, apply cycle](003-lab-orientation-the-nv-set-diff-apply-cycle.md) | Cumulus / NVUE | RUN | Day 3 U3 (NVUE) | passed |
| 004 | [Port admin up/down and LLDP neighbors](004-port-admin-up-down-and-lldp-neighbors.md) | Cumulus / NVUE | RUN | Day 3 U4 (Interface), Day 3 U2 (LLDP) | passed |
| 005 | [IP addresses, loopback and ping](005-ip-addresses-loopback-and-ping.md) | Cumulus / NVUE | RUN | Day 3 U4 (Interface Configuration) | passed |
| 006 | [MTU and jumbo ping with DF](006-mtu-and-jumbo-ping-with-df.md) | Cumulus / NVUE | RUN | Day 3 U4 (link mtu) | passed |
| 007 | [nv config diff, detach and history](007-nv-config-diff-detach-and-history.md) | Cumulus / NVUE | RUN | Day 3 U3 (nv config diff/history) | passed |
| 008 | [nv config patch and replace with YAML](008-nv-config-patch-and-replace-with-yaml.md) | Cumulus / NVUE | RUN | Day 4 lab guide Practice 1 (patch/replace) | passed |
| 009 | [Factory state: nv config apply empty](009-factory-state-nv-config-apply-empty.md) | Cumulus / NVUE | RUN | Day 4 lab guide Practice 1 | passed |
| 010 | [Reading routes: FRR table vs kernel](010-reading-routes-frr-table-vs-kernel.md) | Routing | RUN | Day 4 U10 (FRR Protocol Stack) | passed |
| 011 | [InfiniBand: HCA identity with ibstat](011-infiniband-hca-identity-with-ibstat.md) | InfiniBand | RUN | Day 2 U2 (ibstat), hands-on P1 | passed |
| 012 | [InfiniBand: inventory with ibhosts and ibswitches](012-infiniband-inventory-with-ibhosts-and-ibswitches.md) | InfiniBand | RUN | Day 2 hands-on P1-P2 | passed |
| 013 | [GUID, LID and GID: the three InfiniBand addresses](013-guid-lid-and-gid-the-three-infiniband-addresses.md) | InfiniBand | RUN | Day 2 U2 (GUID, LID, GID) | passed |
| 014 | [AI storage: NFS, parallel file system, object](014-ai-storage-nfs-parallel-file-system-object.md) | Storage | THEORY | Day 1 U3 (Storage for AI) | - |
| 015 | [Checkpoint size and write time](015-checkpoint-size-and-write-time.md) | Storage | CALC | Day 1 U3 (training workflow) | passed |
| 016 | [MIG: maximum GPU instances per system](016-mig-maximum-gpu-instances-per-system.md) | MIG | CALC | Day 1 U4 (MIG) | passed |
| 017 | [Base Command Manager: head node, CMDaemon, image](017-base-command-manager-head-node-cmdaemon-image.md) | BCM | THEORY | Day 5 U1 (BCM Overview) | - |
| 018 | [Kubernetes: node, pod, namespace, job](018-kubernetes-node-pod-namespace-job.md) | Kubernetes | THEORY | Day 5 U5.2 (Kubernetes Overview) | - |
| 019 | [Slurm vs Kubernetes for AI workloads](019-slurm-vs-kubernetes-for-ai-workloads.md) | Control Plane | THEORY | Day 1 outline (K8s vs Slurm), Day 5 | - |
| 020 | [Security principles: zero trust and control plane isolation](020-security-principles-zero-trust-and-control-plane.md) | Security | THEORY | Day 1 U2 (zero trust), Day 2 U5 | - |

## Level 2 - Basic

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 021 | [VLAN access port and isolation](021-vlan-access-port-and-isolation.md) | Layer 2 | RUN | Day 3 U5 (VLAN-aware bridge) | passed |
| 022 | [Trunk between switches and the native VLAN](022-trunk-between-switches-and-the-native-vlan.md) | Layer 2 | RUN | Day 3 U5 (trunk and native VLAN) | passed |
| 023 | [STP: choosing the root bridge](023-stp-choosing-the-root-bridge.md) | Layer 2 | RUN | Day 3 U7 (STP) | passed |
| 024 | [STP: blocked ports break the loop](024-stp-blocked-ports-break-the-loop.md) | Layer 2 | RUN | Day 3 U7 (STP) | passed |
| 025 | [LACP bond between the leaves](025-lacp-bond-between-the-leaves.md) | Layer 2 | RUN | Day 3 U6 (Bonds) | passed |
| 026 | [Bond member failover](026-bond-member-failover.md) | Layer 2 | RUN | Day 3 U6 (Bonds) | passed |
| 027 | [Misconfiguration: LACP on one side, static on the other](027-misconfiguration-lacp-on-one-side-static-on-the-.md) | Layer 2 | RUN | Day 3 U6 (mode bond) | passed |
| 028 | [SVI and inter-VLAN routing](028-svi-and-inter-vlan-routing.md) | Layer 2/3 | RUN | Day 4 U9 (SVI) | passed |
| 029 | [VRR: virtual gateway with a shared MAC](029-vrr-virtual-gateway-with-a-shared-mac.md) | Layer 2/3 | RUN | Day 4 U9 (VRR) | passed |
| 030 | [Bridge MAC table](030-bridge-mac-table.md) | Layer 2 | RUN | Day 3 U5 (bridge) | passed |
| 031 | [/31 point-to-point link](031-31-point-to-point-link.md) | Routing | RUN | Day 4 U9/U10 | passed |
| 032 | [BGP unnumbered: the first session](032-bgp-unnumbered-the-first-session.md) | BGP | RUN | Day 4 U13 (BGP Unnumbered) | passed |
| 033 | [BGP: advertising loopbacks and prefixes](033-bgp-advertising-loopbacks-and-prefixes.md) | BGP | RUN | Day 4 U13 | passed |
| 034 | [ASN plan and router-id](034-asn-plan-and-router-id.md) | BGP | RUN | Day 4 U12 (BGP in the Data Center) | passed |
| 035 | [ECMP: two equal-cost paths](035-ecmp-two-equal-cost-paths.md) | BGP | RUN | Day 4 U12 | passed |
| 036 | [InfiniBand: link status with iblinkinfo](036-infiniband-link-status-with-iblinkinfo.md) | InfiniBand | RUN | Day 2 hands-on P2 | passed |
| 037 | [InfiniBand: the master subnet manager](037-infiniband-the-master-subnet-manager.md) | InfiniBand | RUN | Day 2 U2 and hands-on P4 | passed |
| 038 | [InfiniBand: the Linear Forwarding Table](038-infiniband-the-linear-forwarding-table.md) | InfiniBand | RUN | Day 2 U2 (LFT) and hands-on P4 | passed |
| 039 | [InfiniBand: ibtracert, rail-local vs cross-rail](039-infiniband-ibtracert-rail-local-vs-cross-rail.md) | InfiniBand | RUN | Day 2 hands-on P5 | passed |
| 040 | [InfiniBand: port counters with perfquery](040-infiniband-port-counters-with-perfquery.md) | InfiniBand | RUN | Day 2 hands-on P2 | passed |
| 041 | [MIG: valid profile combinations](041-mig-valid-profile-combinations.md) | MIG | CALC | Day 1 U4 (MIG profile) | passed |
| 042 | [Drill: nvidia-smi and DCGM](042-drill-nvidia-smi-and-dcgm.md) | GPU tools | DRILL | Day 1 outline (DCGM), Day 1 U4 | - |
| 043 | [Drill: cmsh basics (device and category)](043-drill-cmsh-basics-device-and-category.md) | BCM | DRILL | Day 5 U2 and hands-on P1 | - |
| 044 | [Drill: GPU containers and NGC](044-drill-gpu-containers-and-ngc.md) | Container | DRILL | Day 1 outline (NGC, Docker) | - |
| 045 | [Theoretical InfiniBand throughput with the bandwidth factor](045-theoretical-infiniband-throughput-with-the-bandw.md) | Performance | CALC | Day 5 Basic Performance Training | passed |

## Level 3 - Intermediate

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 046 | [BGP peer-group](046-bgp-peer-group.md) | BGP | RUN | Day 4 U12 (peer-group) | passed |
| 047 | [BGP timers: keepalive and hold](047-bgp-timers-keepalive-and-hold.md) | BGP | RUN | Day 4 U12 (timers) | passed |
| 048 | [BFD: fast link failure detection](048-bfd-fast-link-failure-detection.md) | BGP | RUN | Day 4 U12 (BFD) | passed |
| 049 | [Redistribute connected](049-redistribute-connected.md) | BGP | RUN | Day 4 U12 (redistribute) | passed |
| 050 | [BGP numbered neighbor with an IP address](050-bgp-numbered-neighbor-with-an-ip-address.md) | BGP | RUN | Day 4 U11 (BGP Overview) | passed |
| 051 | [Why don't spines see each other's loopbacks?](051-why-don-t-spines-see-each-other-s-loopbacks.md) | BGP | RUN | Day 4 lab guide P5 (advanced question) | passed |
| 052 | [Prefix aggregation](052-prefix-aggregation.md) | BGP | RUN | Day 4 U12 (aggregation) | passed |
| 053 | [Static VXLAN with head-end replication](053-static-vxlan-with-head-end-replication.md) | VXLAN | RUN | Day 4 U14 (VXLAN) | passed |
| 054 | [EVPN L2 VNI end to end](054-evpn-l2-vni-end-to-end.md) | EVPN | RUN | Day 4 U15 (EVPN) | passed |
| 055 | [Different VLANs per leaf, same VNI](055-different-vlans-per-leaf-same-vni.md) | EVPN | RUN | Day 4 lab guide P6 | passed |
| 056 | [EVPN route types: Type-2 and Type-3](056-evpn-route-types-type-2-and-type-3.md) | EVPN | RUN | Day 4 U15 (route type) | passed |
| 057 | [Two tenants with the same subnet (overlapping IPs)](057-two-tenants-with-the-same-subnet-overlapping-ips.md) | Multi-tenant | RUN | Day 1 U2 (multi-tenancy), Day 4 U15 | passed |
| 058 | [MTU and jumbo frames across VXLAN](058-mtu-and-jumbo-frames-across-vxlan.md) | VXLAN | RUN | Day 4 U14 (overhead VXLAN) | passed |
| 059 | [Observing BUM flooding in VXLAN](059-observing-bum-flooding-in-vxlan.md) | VXLAN | RUN | Day 4 U14 | passed |
| 060 | [Rail fabric: BGP and BFD ready](060-rail-fabric-bgp-and-bfd-ready.md) | AI fabric | RUN | Day 1 U2 (rail-optimized), Day 2 U2 | passed |
| 061 | [Rail-local vs cross-rail: hop count](061-rail-local-vs-cross-rail-hop-count.md) | AI fabric | RUN | Day 1 U2 (8 rails) | passed |
| 062 | [Policy routing on a multi-NIC GPU server](062-policy-routing-on-a-multi-nic-gpu-server.md) | AI fabric | RUN | Day 1 U2 (multi-NIC HGX) | passed |
| 063 | [ECMP polarization with elephant flows](063-ecmp-polarization-with-elephant-flows.md) | AI fabric | RUN | Day 1 U2 (ECMP), AI lab | passed |
| 064 | [InfiniBand: link failure and SM rerouting](064-infiniband-link-failure-and-sm-rerouting.md) | InfiniBand | RUN | Day 2 U2 (SM), ibsim | passed |
| 065 | [InfiniBand: the updn routing engine](065-infiniband-the-updn-routing-engine.md) | InfiniBand | RUN | Day 2 U2 (routing engine) | passed |
| 066 | [InfiniBand: finding a problem port from counters](066-infiniband-finding-a-problem-port-from-counters.md) | InfiniBand | RUN | Day 2 U3 (ibdiagnet counters) | passed |
| 067 | [InfiniBand: comparing topology snapshots](067-infiniband-comparing-topology-snapshots.md) | InfiniBand | RUN | Day 2 U4 (UFM topology compare) | passed |
| 068 | [Drill: the ibdiagnet fabric debug flow](068-drill-the-ibdiagnet-fabric-debug-flow.md) | InfiniBand | DRILL | Day 2 U3 (ibdiagnet) | - |
| 069 | [Two-tier fat tree capacity](069-two-tier-fat-tree-capacity.md) | Design | CALC | Day 1 U2 (2K rail pod) | passed |
| 070 | [Writing and validating a mig-parted configuration](070-writing-and-validating-a-mig-parted-configuratio.md) | MIG | RUN | Day 1 U4 (mig-parted config) | passed |

## Level 4 - Advanced

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 071 | [UFM: architecture, features and HA](071-ufm-architecture-features-and-ha.md) | InfiniBand | THEORY | Day 2 U4 (UFM) | - |
| 072 | [UFM: traffic map, health and topology compare](072-ufm-traffic-map-health-and-topology-compare.md) | InfiniBand | THEORY | Day 2 U4 (UFM dashboard) | - |
| 073 | [PKEY: full and limited membership bit](073-pkey-full-and-limited-membership-bit.md) | Security | CALC | Day 2 U5 (Partitions/PKEY) | passed |
| 074 | [Configuring tenant partitions in OpenSM](074-configuring-tenant-partitions-in-opensm.md) | Security | RUN | Day 2 U5 (partitions.conf) | passed |
| 075 | [Reference scale: 8 PODs x 2K rail](075-reference-scale-8-pods-x-2k-rail.md) | Design | CALC | Day 1 U2 (16.384 GPU) | passed |
| 076 | [Measured uplink failover with BFD](076-measured-uplink-failover-with-bfd.md) | AI fabric | RUN | Day 4 U12 (BFD), UC1 | passed |
| 077 | [Single spine failure and blast radius](077-single-spine-failure-and-blast-radius.md) | AI fabric | RUN | UC1 | passed |
| 078 | [Single rail-leaf failure: blast radius per rail](078-single-rail-leaf-failure-blast-radius-per-rail.md) | AI fabric | RUN | UC1 | passed |
| 079 | [End-to-end 9000-byte jumbo frames in the rail fabric](079-end-to-end-9000-byte-jumbo-frames-in-the-rail-fa.md) | AI fabric | RUN | Day 5 Performance (MTU) | passed |
| 080 | [Tenant leak caused by a misconfigured port](080-tenant-leak-caused-by-a-misconfigured-port.md) | Multi-tenant | RUN | UC2 | passed |
| 081 | [EVPN ARP/ND suppression](081-evpn-arp-nd-suppression.md) | EVPN | RUN | Day 4 U15 | passed |
| 082 | [Symmetric routing: VRF and L3 VNI](082-symmetric-routing-vrf-and-l3-vni.md) | EVPN | RUNVRF | Day 4 U16-U17 | needs VRF |
| 083 | [Type-5 routes and tenant prefix advertisement](083-type-5-routes-and-tenant-prefix-advertisement.md) | EVPN | RUNVRF | Day 4 U16 | needs VRF |
| 084 | [BCM: priority of node vs category vs overlay roles](084-bcm-priority-of-node-vs-category-vs-overlay-role.md) | BCM | CALC | Day 5 U2 (Roles, overlay) | passed |
| 085 | [Drill: BCM monitoring, triggers and actions](085-drill-bcm-monitoring-triggers-and-actions.md) | BCM | DRILL | Day 5 U3 (Monitoring) | - |
| 086 | [Drill: internal and external LDAP users](086-drill-internal-and-external-ldap-users.md) | BCM | DRILL | Day 5 U4 (User management) | - |
| 087 | [Kubernetes manifest: a 1-GPU Pod and a namespace quota](087-kubernetes-manifest-a-1-gpu-pod-and-a-namespace-.md) | Kubernetes | RUN | Day 5 U5.2 (namespace quota, GPU) | passed |
| 088 | [GPU Operator and Network Operator](088-gpu-operator-and-network-operator.md) | Kubernetes | THEORY | Day 5 U5.2 (GPU and Network Operator) | - |
| 089 | [Drill: multi-node GPU job with Slurm](089-drill-multi-node-gpu-job-with-slurm.md) | Slurm | DRILL | Day 1 outline (Slurm), Day 5 | - |
| 090 | [Drill: benchmark discipline (NUMA, core isolation, hugepages)](090-drill-benchmark-discipline-numa-core-isolation-h.md) | Performance | DRILL | Day 5 Basic Performance Training | - |

## Level 5 - Expert

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 091 | [Designing a 1,024-GPU fabric: servers, leaves, spines](091-designing-a-1-024-gpu-fabric-servers-leaves-spin.md) | Design | CALC | Day 1 U2 (reference architecture) | passed |
| 092 | [Designing multi-tenancy across all layers](092-designing-multi-tenancy-across-all-layers.md) | Design | THEORY | Day 1 U2, Day 2 U5, Day 5 | - |
| 093 | [Incident: slow fabric caused by ECMP polarization](093-incident-slow-fabric-caused-by-ecmp-polarization.md) | Incidents | RUN | UC3 | passed |
| 094 | [Incident: tenant leak, detection and repair](094-incident-tenant-leak-detection-and-repair.md) | Incidents | RUN | UC2 | passed |
| 095 | [InfiniBand incident: a degraded link and draining it](095-infiniband-incident-a-degraded-link-and-draining.md) | Incidents | RUN | Day 2 U3, U4 | passed |
| 096 | [Incident: inconsistent MTU along the path](096-incident-inconsistent-mtu-along-the-path.md) | Incidents | RUN | Day 5 Performance (MTU) | passed |
| 097 | [Ethernet capstone: build the rail fabric from scratch until verification passes](097-ethernet-capstone-build-the-rail-fabric-from-scr.md) | Capstone | RUN | All Day 3-4, Day 1 U2 | passed |
| 098 | [InfiniBand capstone: the daily operations runbook](098-infiniband-capstone-the-daily-operations-runbook.md) | Capstone | RUN | Day 2 all | passed |
| 099 | [Cluster capstone: from rack to a running job (end-to-end checklist)](099-cluster-capstone-from-rack-to-a-running-job-end-.md) | Capstone | THEORY | All Day 1-5 | - |
| 100 | [Final exam: 20 questions across all topics](100-final-exam-20-questions-across-all-topics.md) | Exam | THEORY | All material | - |

## Level 6 - Specialist

| # | Use case | Area | Type | Source | Status |
|---|---|---|---|---|---|
| 101 | [ECN (RED) marking probability](101-ecn-red-marking-probability.md) | Congestion & lossless | CALC | Day 3 (QoS/RoCE), Day 1 U2 | passed |
| 102 | [Congestion without ECN: packets are dropped](102-congestion-without-ecn-packets-are-dropped.md) | Congestion & lossless | RUN | Day 3 (QoS/RoCE), lab ECN | passed |
| 103 | [ECN enabled: marking replaces drops](103-ecn-enabled-marking-replaces-drops.md) | Congestion & lossless | RUN | Day 3 (QoS/RoCE), lab ECN | passed |
| 104 | [Tuning ECN thresholds: low vs high](104-tuning-ecn-thresholds-low-vs-high.md) | Congestion & lossless | RUN | Day 3 (QoS/RoCE), tuning | passed |
| 105 | [Computing PFC headroom](105-computing-pfc-headroom.md) | Congestion & lossless | CALC | Day 1 U2, Day 3 (PFC) | passed |
| 106 | [RoCE configuration drill: PFC + ECN on Cumulus](106-roce-configuration-drill-pfc-ecn-on-cumulus.md) | Congestion & lossless | DRILL | Day 3 (QoS/RoCE) | - |
| 107 | [PFC: lossless vs lossy (model)](107-pfc-lossless-vs-lossy-model.md) | Congestion & lossless | RUN | Day 3 (PFC), model | passed |
| 108 | [Head-of-line blocking caused by PFC (model)](108-head-of-line-blocking-caused-by-pfc-model.md) | Congestion & lossless | RUN | Day 3 (PFC), model | passed |
| 109 | [DCQCN converges to a fair share (model)](109-dcqcn-converges-to-a-fair-share-model.md) | Congestion & lossless | RUN | Day 3 (RoCE/DCQCN), model | passed |
| 110 | [ECN thresholds set the queue depth (model)](110-ecn-thresholds-set-the-queue-depth-model.md) | Congestion & lossless | RUN | Day 3 (RoCE/DCQCN), tuning | passed |
| 111 | [Designing a lossless network: ECN, PFC or adaptive routing?](111-designing-a-lossless-network-ecn-pfc-or-adaptive.md) | Congestion & lossless | THEORY | Day 3, Day 1 U2 | - |
| 112 | [4-node ring all-reduce over the fabric](112-4-node-ring-all-reduce-over-the-fabric.md) | Distributed compute | RUN | Day 1 U1-U2 (collective), lab compute | passed |
| 113 | [One slow link slows the whole all-reduce](113-one-slow-link-slows-the-whole-all-reduce.md) | Distributed compute | RUN | Day 1 U2 (collective), performa | passed |
| 114 | [All-reduce survives an uplink failure](114-all-reduce-survives-an-uplink-failure.md) | Distributed compute | RUN | Day 4 (BGP ECMP), UC1 | passed |
| 115 | [NCCL all-reduce algbw and busbw](115-nccl-all-reduce-algbw-and-busbw.md) | Distributed compute | CALC | Day 1 U1-U2 (NCCL) | passed |
| 116 | [Compute benchmark drill: nccl-tests, ib_write_bw, dcgmi](116-compute-benchmark-drill-nccl-tests-ib-write-bw-d.md) | Distributed compute | DRILL | Day 1 U1, Day 2 hands-on, performa | - |

## By area

| Area | Use case |
|---|---|
| NCP Architecture | 001 |
| GPU Fundamentals | 002 |
| Cumulus / NVUE | 003, 004, 005, 006, 007, 008, 009 |
| Routing | 010, 031 |
| InfiniBand | 011, 012, 013, 036, 037, 038, 039, 040, 064, 065, 066, 067, 068, 071, 072 |
| Storage | 014, 015 |
| MIG | 016, 041, 070 |
| BCM | 017, 043, 084, 085, 086 |
| Kubernetes | 018, 087, 088 |
| Control Plane | 019 |
| Security | 020, 073, 074 |
| Layer 2 | 021, 022, 023, 024, 025, 026, 027, 030 |
| Layer 2/3 | 028, 029 |
| BGP | 032, 033, 034, 035, 046, 047, 048, 049, 050, 051, 052 |
| GPU tools | 042 |
| Container | 044 |
| Performance | 045, 090 |
| VXLAN | 053, 058, 059 |
| EVPN | 054, 055, 056, 081, 082, 083 |
| Multi-tenant | 057, 080 |
| AI fabric | 060, 061, 062, 063, 076, 077, 078, 079 |
| Design | 069, 075, 091, 092 |
| Slurm | 089 |
| Incidents | 093, 094, 095, 096 |
| Capstone | 097, 098, 099 |
| Exam | 100 |
| Congestion & lossless | 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111 |
| Distributed compute | 112, 113, 114, 115, 116 |
