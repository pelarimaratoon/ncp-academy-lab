"""English overlay, level 4 (071-090)."""
from curriculum.api import E

E(71, title="UFM: architecture, features and HA",
  goal="Explain what UFM manages and how its high availability works.",
  steps=["Draw: UFM server, SM, SHARP aggregation manager, REST API, GUI, fabric.", "Name the main features and the deployment forms."],
  solution="""Function  : manages the Subnet Manager and SHARP services; automatic discovery, central device management, provisioning, software/FW upgrades.
Features  : fabric and cluster validation, network telemetry, traffic/performance/health monitoring, reports, comprehensive REST API, web GUI.
Forms     : software or appliance (1U, MLNX-OS); full management or monitoring-only mode.
HA        : at least two instances (an appliance pair) with heartbeat/synchronization (VIP, DRBD): one active, one standby.""",
  qa=[("Why manage the SM with UFM instead of standalone OpenSM?", "UFM adds a GUI, telemetry, events, topology compare and integrated HA; standalone OpenSM only provides the SM function."),
      ("What is SHARP?", "In-network aggregation: switches take part in the reduction to speed up collectives; managed by the Aggregation Manager.")])

E(72, title="UFM: traffic map, health and topology compare",
  goal="Read the UFM dashboard to find faulty devices and topology changes.",
  steps=["Study the traffic map tiers and the meaning of the BW vs CBW bars.", "Explain the master topology snapshot and the comparison reports."],
  solution="""Tier 1: traffic injected by all adapters.    Tier 2: edge switch -> core (leaf -> spine).
Tier 3: core -> edge switch (spine -> leaf).  Tier 4: edge switch -> adapter.
Green bar = bandwidth (%), red = congested bandwidth (CBW, %); min/average/max are shown.
Topology Compare: the master snapshot is stored as the reference (e.g. /opt/ufm/files/periodicTopo/master.topo); daily and custom reports compare the new state.
Health: system health logs, SM fabric logs, events filtered by severity/time/word; event thresholds and TTL are configurable.""",
  qa=[("Which tier shows a hot spot in the spines?", "Tiers 2 and 3 (leaf to spine and back); high red CBW means congestion there.")])

E(73, title="PKEY: full and limited membership bit",
  goal="Extract the partition number and the membership from a 16-bit PKEY value.",
  steps=["The most significant bit (MSB) of the PKEY: 1 = full member, 0 = limited member.", "Partition number = the 15 low bits.", "PKEY 0x8001: full member of partition 0x0001."],
  solution="""Communication rules: full<->full yes; full<->limited yes; limited<->limited NO.
Example: 0xFFFF = default partition (0x7FFF) full; 0x7FFF = limited.
Use of limited: storage targets (initiators do not talk to each other), IPoIB management network.""",
  qa=[("Should the SM be full or limited?", "Full; other members are limited so they can only talk to the SM/target, not to each other."), ("Who enforces PKEY?", "The receiver at the link layer (HCA); the SM fills the port PKEY tables.")])

E(74, title="Configuring tenant partitions in OpenSM",
  goal="Write a partitions.conf for two tenants and load it into the SM (PKEY enforcement is not simulated).",
  steps=["Edit `/etc/opensm/partitions.conf` in the simulator container.", "Format: `<name>=<pkey>, ipoib : <portguid>=full, ...;`.", "`pkill -HUP opensm`; make sure the SM stays MASTER."],
  checks=["two tenant partitions are written", "the SM stays master after the reload"],
  qa=[("What does ipoib mean in a partition definition?", "A flag that makes the SM create the IPoIB multicast group for that partition."), ("Why can't it be tested in the simulator?", "ibsim does not enforce PKEY on the data path and the SA refuses PKey table queries from untrusted requesters.")])

E(75, title="Reference scale: 8 PODs x 2K rail",
  goal="Compute the total GPU count of the reference scale-out design.",
  steps=["One 2K rail POD = 2048 GPUs; scale = 8 PODs."],
  solution="8 x 2048 = 16,384 GPUs (as in the material: up to 16k GPUs)",
  qa=[("What is an SU?", "Scalable Unit: a repeated block of servers and leaves; one POD consists of 8 SUs.")])

E(76, title="Measured uplink failover with BFD",
  goal="Cut the active uplink while traffic runs and measure the outage.",
  steps=["`python3 validation/usecases.py uc1-failover`.", "Result: an outage of hundreds of ms."],
  checks=["outage <= 2 seconds (BFD)"],
  qa=[("How can it be made shorter?", "More aggressive BFD timers (e.g. 100 ms x 3) and fast local ECMP (prefix-independent convergence).")])

E(77, title="Single spine failure and blast radius",
  goal="Shut all ports of spine1 and make sure every rail stays connected through spine2.",
  steps=["On spine1: `ip link set swp1..4 down`.", "Cross-rail ping still works.", "Leaf1 now has a single next hop."],
  checks=["cross-rail stays alive", "the next hop through spine1 (swp9) is gone from the kernel table"],
  qa=[("How much cross-rail capacity is left?", "Half (one of two spines); that is why the design keeps 1:1 oversubscription when healthy and monitors headroom.")])

E(78, title="Single rail-leaf failure: blast radius per rail",
  goal="Shut every server port on leaf2 and see that only rail 2 is affected.",
  steps=["On leaf2: shut swp1-4 (server ports).", "Rail 1 keeps working; the rail 2 NICs are unreachable."],
  checks=["rail 1 is unaffected", "gpu2's rail 2 NIC is unreachable"],
  qa=[("What is the failure benefit of rail-optimized design?", "Losing one leaf only reduces each server's bandwidth by 1/8 (one rail) instead of cutting the server off.")])

E(79, title="End-to-end 9000-byte jumbo frames in the rail fabric",
  goal="Prove that MTU 9000 is consistent from the server across the leaf and the spine.",
  steps=["`ip route flush cache` (drop the PMTU cached from earlier tests).", "`ping -M do -s 8972 -I 10.1.1.1 10.2.2.1`.", "`-s 8973` fails at the source (above MTU 9000)."],
  checks=["9000 bytes pass cross-rail", "9001 bytes are rejected"],
  qa=[("What is the PMTU cache?", "The kernel stores the path MTU learned from an ICMP 'fragmentation needed' for several minutes; after the MTU is fixed, `ip route flush cache` makes sure the old value is gone."),
      ("Why must the MTU be consistent end to end?", "One hop with a small MTU drops DF packets or forces PMTUD and fragmentation that ruins RDMA/TCP performance.")])

E(80, title="Tenant leak caused by a misconfigured port",
  goal="Show that one port in the wrong VLAN breaks tenant isolation.",
  steps=["Start from UC2 (`make uc UC=2 A=up`).", "On leaf2 move swp9 (tenant B) to VLAN 100 (tenant A).", "host1 can now reach host4."],
  checks=["the tenant isolation leaks"],
  qa=[("How do you prevent it?", "A single source of truth (IaC), automatic validation after changes, and auditing port configuration against the tenant inventory.")])

E(81, title="EVPN ARP/ND suppression",
  goal="Reduce ARP flooding in the overlay with suppression on the VTEP.",
  steps=["`make solve P=06`, then `nv set nve vxlan arp-nd-suppress on` on both leaves.", "`bridge -d link show dev vxlan10`: neigh_suppress on."],
  checks=["neigh_suppress is active on vxlan10", "connectivity stays normal"],
  qa=[("How does suppression work?", "The VTEP answers ARP from the neighbor table built from EVPN Type-2 so requests are not flooded to every VTEP.")])

E(82, title="Symmetric routing: VRF and L3 VNI",
  goal="Distributed inter-subnet routing with an anycast gateway and one transit VNI per tenant.",
  steps=["`make solve P=07` (needs a kernel with VRF).", "host1 -> host4 through the two VRR gateways.", "`show evpn vni`: VNI 4001 of type L3."],
  checks=["L3 VNI 4001", "symmetric routing host1 -> host4"],
  qa=[("What is the difference between symmetric and asymmetric?", "Symmetric: both ingress and egress route through the L3 VNI so leaves do not need every subnet; asymmetric: only the ingress routes.")])

E(83, title="Type-5 routes and tenant prefix advertisement",
  goal="Advertise tenant prefixes (not only host /32s) through EVPN Type-5.",
  steps=["Start from P07; add `redistribute connected` to the VRF NVIDIA.", "`show bgp l2vpn evpn route type prefix`."],
  checks=["Type-5 routes are shown"],
  qa=[("When is Type-5 needed?", "For subnets behind a router/VRF or an external default route, which are not learned through MAC/IP Type-2.")])

E(84, title="BCM: priority of node vs category vs overlay roles",
  goal="Decide which role applies when there are roles from the category (250), an overlay (500 default) and the node (750).",
  steps=["A role at category level has a fixed priority of 250; at node level a fixed 750.", "An overlay uses 0-1000 except 250 and 750; the default is 500.", "The highest priority wins."],
  solution="A role assigned directly to the node (750) beats the default overlay (500) and the category role (250).",
  qa=[("Can an overlay have priority 750?", "No: 250 and 750 are forbidden for overlays so they are not ambiguous with category and node roles.")])

E(85, title="Drill: BCM monitoring, triggers and actions",
  goal="Understand the chain data producer -> measurable -> trigger -> action (not executed: there is no BCM).",
  steps=["Build an example: CPU temperature >= 100 C triggers a node power off."],
  drill=["Data producer (sampling), measurable (metric, health check PASS/FAIL/UNKNOWN, enumeration), consolidator (day/hour/week average), trigger (true/false expression), action (script).",
         "0 debug/info, 10 notice, 20 warning, 30 error, 40 alert; triggers are also monitored for flapping.",
         "PowerOn, PowerOff, PowerReset, Drain, Undrain, Reboot, Shutdown, ImageUpdate, Event, killprocess, remount, testaction, e-mail to admins.", "Disables the ldap health check through cmsh."],
  qa=[("What is flapping?", "A measurable that goes above and below the threshold repeatedly in a short time; BCM raises a flapping alert.")])

E(86, title="Drill: internal and external LDAP users",
  goal="Manage users in BCM and understand external LDAP integration (not executed).",
  steps=["Write the commands to create and delete a user in cmsh.", "List the requirements for external LDAP integration."],
  drill=["Create a user; a password is required before the user can log in.", "Delete a user (option -d).",
         "Port 636 on the head node ShoreWall must be open; the head node and external nodes must resolve each other; the ldap health check is modified (permanent user) or disabled; LDAP clients point straight to the external server for small clusters, replication (provider -> consumer) for large ones; ports 389/689 open."],
  qa=[("Why replicate LDAP for large clusters?", "It reduces traffic to the external server and keeps logins working when the external server is hard to reach.")])

E(87, title="Kubernetes manifest: a 1-GPU Pod and a namespace quota",
  goal="Write a Pod that requests 1 GPU and a namespace ResourceQuota, with the skeleton validated automatically.",
  steps=["Pod: CUDA image, command nvidia-smi, `resources.limits.nvidia.com/gpu: 1`.", "Namespace tenant-a with a ResourceQuota `requests.nvidia.com/gpu: \"4\"`."],
  checks=["the Namespace/ResourceQuota/Pod manifest is valid"],
  qa=[("What makes a pod fail to start when the quota is exhausted?", "The ResourceQuota rejects pods that exceed the namespace's total GPU requests; the pod is rejected at admission.")])

E(88, title="GPU Operator and Network Operator",
  goal="Explain the components the operators install so pods can use GPUs and RDMA NICs (a general summary; compare with the slides).",
  steps=["List the components per operator.", "Explain what changes when a node is added."],
  solution="""GPU Operator    : automates the NVIDIA driver, container toolkit, device plugin (resource nvidia.com/gpu), DCGM exporter, feature discovery, MIG manager.
Network Operator: automates the MOFED driver, RDMA/SR-IOV device plugin, secondary CNI (e.g. Multus) so pods get an RDMA interface.
New node        : the operator installs the components on nodes labelled GPU/NIC automatically.""",
  qa=[("Why use an operator instead of installing drivers by hand?", "Consistent versions, coordinated upgrades and self-healing through the Kubernetes controller pattern.")])

E(89, title="Drill: multi-node GPU job with Slurm",
  goal="Write an sbatch script for 2 nodes x 8 GPUs (a general summary; not executed: there is no Slurm).",
  steps=["Decide the nodes, tasks per node and GPUs per node.", "Submit with sbatch and watch with squeue."],
  drill=["Two nodes, one task per GPU, 8 GPUs per node through gres.", "Submit the job, see the queue, see the node status.", "Cancel a job."],
  qa=[("Why one task per GPU?", "Every framework rank (e.g. PyTorch DDP) owns one GPU; srun spreads the ranks across all GPUs.")])

E(90, title="Drill: benchmark discipline (NUMA, core isolation, hugepages)",
  goal="Prepare the benchmark environment so results come close to line rate (not executed: there is no NIC/GPU).",
  steps=["Pick cores on the same NUMA node as the NIC.", "Isolate cores from the OS scheduler.", "Allocate hugepages to reduce memory overhead."],
  drill=["Pins the process to core 10 on NUMA 0 (the CX7 NIC sits on NUMA 0: cores 0-51,104-155).", "Takes the cores out of general scheduling so they are fully available to the benchmark.",
         "Reserves 80 hugepages of 1 GB: large-block memory allocation, fewer page table entries.", "Checks the DIMMs and their speed: TCP tests need a lot of memory bandwidth."],
  qa=[("Why does NUMA matter?", "Memory/NIC access across NUMA nodes is slower; pin the process to the NUMA node where the NIC is installed."), ("When is a benchmark CPU-bound?", "TCP, message rate and medium-size RDMA bandwidth: the CPU does a lot of work per packet.")])
