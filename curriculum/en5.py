"""English overlay, level 5 (091-100)."""
from curriculum.api import E

E(91, title="Designing a 1,024-GPU fabric: servers, leaves, spines",
  goal="Compute the requirements of a non-blocking compute fabric for 1,024 GPUs with 64-port switches.",
  steps=["An HGX server = 8 GPUs -> number of servers.", "Every GPU uses 1 port; a leaf has 32 ports down -> number of leaves.", "Non-blocking: 32 uplinks per leaf; spine has 64 ports -> number of spines."],
  solution="""servers = 1024/8 = 128;  leaves = 1024/32 = 32;  spines = (32 leaves x 32 uplinks)/64 ports = 16
Total compute ports = 1024 + 1024 leaf-spine cables. Note: a rail-optimized design splits the leaves per rail (8 rails), so 32 leaves = 8 rails x 4 leaves per rail.""",
  qa=[("What if 2:1 oversubscription is allowed?", "A leaf of 43 down : 21 up; the number of spines drops by about half but cross-rail collectives can stall; avoid it for large-scale training.")])

E(92, title="Designing multi-tenancy across all layers",
  goal="Design tenant isolation from the network to the orchestration and show the control point of each layer.",
  steps=["Pick the mechanism for the compute fabric, tenant access, storage, orchestration and management.", "Write down who/what enforces it and how to audit it."],
  solution="""Compute fabric (IB)  : PKEY per tenant (full/limited), M_Key to protect management; multi-tenant SHARP.
Tenant access (Eth)  : VNI per tenant (L2) and VRF + L3 VNI (L3); BlueField-3 as the zero-trust boundary.
Storage               : storage network segmentation + access policy on the storage side; offloaded to BF3.
Orchestration         : Kubernetes namespaces + ResourceQuota + RBAC; Slurm partitions/accounts.
Management            : control plane isolated from compute; BCM RBAC, audit trail, LDAP.
Audit                 : IaC as the source of truth, automatic validation (like make verify), topology compare, logs.""",
  qa=[("What is the most common isolation failure point?", "Manual misconfiguration (port in the wrong VLAN/VNI, wrong PKEY) and a management path that is not separated."),
      ("How do you prove isolation to an auditor?", "Automated negative tests (tenant A cannot reach B) at every layer, run periodically and attached as evidence.")])

E(93, title="Incident: slow fabric caused by ECMP polarization",
  goal="Diagnose and fix traffic piling up on a single uplink.",
  steps=["Symptom: throughput between servers is far below capacity and one uplink is saturated.", "Measure the distribution: `python3 validation/usecases.py uc3-measure`.", "Root cause: hash policy 0 (L3). Fix: `sysctl -w net.ipv4.fib_multipath_hash_policy=1`.", "Measure again."],
  checks=["the incident is reproduced: one uplink >= 90%", "after the fix the traffic is balanced"],
  qa=[("Why is the L3 hash bad for AI?", "A few large IP pairs produce few big flows; without ports in the hash they pile onto the same path.")])

E(94, title="Incident: tenant leak, detection and repair",
  goal="Detect the wrong-VLAN port through an audit and restore isolation.",
  steps=["Symptom: tenant B sees tenant A hosts.", "Audit: `bridge vlan show dev swp9` on leaf2 shows VLAN 100 (it should be 200).", "Fix: `nv set interface swp9 bridge domain br_default access 200`, apply.", "Repeat the negative test."],
  checks=["the audit finds swp9 in VLAN 100 (wrong)", "the leak is proven", "isolation is restored after the fix"],
  qa=[("Lesson for the process?", "Manual changes without validation trigger incidents; add automatic negative tests to the change pipeline.")])

E(95, title="InfiniBand incident: a degraded link and draining it",
  goal="Find the link with high errors and take it out of the fabric without breaking service.",
  steps=["Inject errors on leaf01 uplink port 21.", "Detect: `perfquery 2 21` shows a high SymbolErrorCounter.", "Mitigate: remove the link (Unlink), re-sweep the SM.", "Verify: every destination goes through port 22 and the path still exists."],
  checks=["the high-error port 21 is detected", "no destination goes through port 21 any more", "traffic still flows through spine02"],
  qa=[("Why is draining better than leaving the erroring link?", "A high-BER link causes retransmissions and collective stalls; removing it beats jittery throughput.")])

E(96, title="Incident: inconsistent MTU along the path",
  goal="Diagnose large-packet failures caused by one hop with a small MTU and fix it.",
  steps=["Host MTU 9000; leaf1 swp1-2 MTU 1500 (wrong).", "Symptom: small pings pass, `ping -M do -s 8972` fails.", "Fix: MTU 9216 on the uplinks, apply, `ip route flush cache` on the host; the large ping passes."],
  checks=["the small ping passes", "the jumbo ping fails (MTU 1500 on the uplinks)", "jumbo passes after the MTU is fixed"],
  qa=[("Why can the symptom be deceptive?", "Small pings, DNS and SSH keep working; only large-segment flows (jumbo RDMA/TCP) fail so the training job just looks hung.")])

E(97, title="Ethernet capstone: build the rail fabric from scratch until verification passes",
  goal="Build a rail-optimized underlay to spec (BGP unnumbered + BFD, 4 rails, 2 spines) and pass every automatic check.",
  steps=["Read the spec in `labs/uc1-rail-fabric/README.md` (addresses 10.<rail>.<server>.0/31, spine ASN 65000, leaf 65001-65004).", "Deploy the skeleton: `make uc UC=1 A=up` (the solution is included; to practise, empty `labs/uc1-rail-fabric/solution/*.nv` and write your own with `nvl load`).",
         "Run `make verify P=uc1`: 11 checks including a measured failover.", "Add one server and one new rail through the UI (`make ui`) and verify."],
  checks=["the 11 capstone checks pass"],
  qa=[("What shows your design is really ready?", "Every automatic check is green including the failure test (failover) and the negative tests, not just a ping that succeeds.")])

E(98, title="InfiniBand capstone: the daily operations runbook",
  goal="Run the daily fabric checks (SM, inventory, links, paths, counters) and the failure scenario until recovery.",
  steps=["Daily checks: sminfo, ibswitches/ibhosts, iblinkinfo, perfquery.", "Scenario: cut a link, detect it, recover (UC4).", "Run `make verify P=ib` and `make verify P=uc4`."],
  checks=["the daily fabric checks pass", "the failure and recovery scenario passes"],
  qa=[("What must be in a real runbook but cannot be simulated here?", "Scheduled ibdiagnet, firmware checks, BER tests, UFM health/topology compare and physical cable handling.")])

E(99, title="Cluster capstone: from rack to a running job (end-to-end checklist)",
  goal="Compose the full validation order before the cluster is handed to tenants.",
  steps=["Order the layers from physical to application.", "Write the pass criteria for each layer."],
  solution="""1 Physical/OOB  : power, cabling (LLDP/PTM match the plan), BMC reachable on the management network.
2 Provisioning  : BCM: nodes discovered, category and software image correct, nodes boot and synchronize.
3 Ethernet      : BGP unnumbered underlay + BFD up, ECMP, consistent MTU, EVPN/VNI per tenant, negative isolation tests.
4 InfiniBand    : SM master (UFM HA), complete LID/LFT, clean ibdiagnet (speed/width, counters), partitions per tenant.
5 Storage       : read/write throughput from all nodes; checkpoint test.
6 GPU           : dcgmi diag, nvidia-smi topo, MIG as planned, NIC benchmark (ib_write_bw) near line rate with correct NUMA.
7 Orchestration : Slurm/K8s; GPU/Network Operator; tenant quotas and namespaces.
8 Security      : RBAC, audit, zero trust, separated control plane.
9 Application   : a multi-node NCCL all-reduce job meets the bus bandwidth target.""",
  qa=[("Which order must not be reversed?", "Physical and network must be healthy before blaming the application; benchmark the NIC before NCCL; NCCL before production jobs.")])

E(100, title="Final exam: 20 questions across all topics",
  goal="Measure mastery of the whole curriculum. Answer without looking at the solutions, then compare.",
  steps=["Answer the 20 questions in the answers section (keep the answers hidden at first).", "Score: >= 16 correct = ready; 12-15 = repeat the use cases of the areas you missed; < 12 = repeat from the earlier levels."],
  qa=[("1. Name three separate networks in the NCP HGX architecture.", "E-W compute (InfiniBand), N-S tenant/in-band (Ethernet), storage; plus out-of-band management."),
      ("2. Why do the spines in eBGP-everywhere share one ASN?", "It simplifies things (transit only); the consequence is that spines do not see each other's loopbacks because of AS-path loop prevention."),
      ("3. Compute IB 400G bandwidth, MTU 4092, overhead 42 B.", "400 x 4092/4134 = 395.9 Gbps."),
      ("4. What determines the LID and who assigns it?", "The Subnet Manager at initialization; different from the factory GUID."),
      ("5. PKEY communication rules?", "full-full yes, full-limited yes, limited-limited no."),
      ("6. Why BFD for an AI fabric?", "Sub-second convergence; a 9-second BGP timer stops the training job."),
      ("7. What is ECMP polarization and its fix?", "Large flows pile onto one path because of the L3 hash; L4 hash/flowlet/adaptive routing/spraying."),
      ("8. VXLAN overhead and a safe underlay MTU?", "50 bytes; an underlay of 9216 for 9000-byte hosts."),
      ("9. VNI vs VLAN?", "A VLAN is local per leaf; a VNI is global per overlay segment."),
      ("10. What are EVPN Type-2, Type-3 and Type-5?", "MAC/IP, inclusive multicast (VTEP flood list), IP prefix."),
      ("11. Why does symmetric routing scale better?", "Leaves do not need every subnet; routing at ingress and egress through the L3 VNI."),
      ("12. Why is an inconsistent MTU dangerous?", "Large packets are dropped while small pings stay normal, so it is hard to detect."),
      ("13. What is MIG and its limit?", "GPU partitioning into up to 7 isolated instances per GPU; 56 per 8-GPU system."),
      ("14. Node category vs software image in BCM?", "A category = shared configuration; an image = the node's filesystem contents."),
      ("15. Role priorities in BCM?", "Category 250, overlay 500 default (0-1000 except 250/750), node 750."),
      ("16. What does ibdiagnet -pc do?", "Clears the counters before a test period."),
      ("17. What does UFM topology compare do?", "Compares the current topology with the master snapshot to find changes."),
      ("18. What does the GPU Operator do?", "Automates the driver, toolkit, device plugin, DCGM exporter and MIG manager."),
      ("19. Why does training need fast reads and cache?", "The dataset is read repeatedly every epoch in random order."),
      ("20. How do you prove tenant isolation?", "Automatic negative tests at each layer and configuration audits, not only positive tests.")])
