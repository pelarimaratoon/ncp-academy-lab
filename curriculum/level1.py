"""Level 1 - Beginner (001-020)."""
from curriculum.api import U, H

U(id=1, level=1, area="NCP Architecture", src="Day 1 U2 (NCP HGX Overview)", kind="THEORY", mins=20,
  title="NCP HGX cluster map: components and networks",
  goal="Name the components of the NCP HGX H100 reference architecture and the role of each network: the mental map for every following use case.",
  steps=["Draw on paper: HGX compute node, leaf, spine, storage, management switch.",
         "Name each network: E-W compute, N-S tenant/in-band, high-speed storage, outer ring (data lake), out-of-band.",
         "Write the technology and purpose of each, then compare with the solution."],
  solution="""E-W compute fabric : InfiniBand NDR (QM9790), 8 rails, non-blocking fat tree; 8 ConnectX-7 per HGX (one per GPU)
N-S tenant access  : Ethernet (SN5600), BlueField-3 2x200GbE per HGX; also carries high-performance storage
High-speed storage : storage converged with tenant access (or a separate fabric)
Outer ring storage : data lake / raw data, minimal requirements
Out-of-band mgmt   : 1GbE, monitors and manages every DC device
Reference scale    : 2K-rail POD, 8 SU per POD, up to 16,384 GPUs (8 PODs x 2K)""",
  qa=[("Why are the compute fabric and the storage/in-band networks separate?", "So compute performance is not disturbed by storage/tenant traffic and security isolation is easier (the reference architecture calls for independent storage and in-band fabrics for maximum performance)."),
      ("What is the role of BlueField-3 in every HGX?", "A DPU for storage/in-band: it offloads and accelerates storage, enables zero-trust bare-metal-as-a-service and separates the infrastructure from the tenant workload.")])

U(id=2, level=1, area="GPU Fundamentals", src="Day 1 U1 (Intro to GPU Computing)", kind="THEORY", mins=15,
  title="GPU vs CPU and the AI, HPC and graphics use cases",
  goal="Explain why AI/HPC runs on GPUs and why the network becomes part of compute performance.",
  steps=["Compare CPU (few complex cores) with GPU (thousands of simple cores) for matrix operations.",
         "Name the three use case groups: graphics, AI, HPC.",
         "Explain why one node is not enough for large models."],
  solution="""CPU: complex instructions, few cores. GPU: simple instructions, far more cores, data processed in parallel.
AI/HPC: the workload is too large for one node -> spread over many nodes -> GPU-to-GPU communication (collectives) becomes the bottleneck -> the network decides performance.""",
  qa=[("Why does the inter-node network affect training time?", "Every iteration the GPUs exchange gradients (all-reduce). If the network is slow or congested the GPUs wait and utilization drops.")])

U(id=3, level=1, area="Cumulus / NVUE", src="Day 3 U3 (NVUE)", kind="RUN", lab="bootcamp", mins=15,
  title="Lab orientation: the nv set, diff, apply cycle",
  goal="Run the basic NVUE cycle: change the pending configuration, view the diff, apply it, and see the result in Linux.",
  steps=["`make shell N=leaf1`.", "Type `nv set system hostname leaf1` and `nv set interface swp1-2`.", "`nv config diff`, then `nv config apply`.",
         "`ip -br link` (swp1-2 UP) and `nv config history`."],
  solution="nv set system hostname leaf1\nnv set interface swp1-2\nnv config diff\nnv config apply",
  pre=[("leaf1", "nv set system hostname leaf1; nv set interface swp1-2; nv config apply")],
  checks=[("leaf1", "ip -br link show swp1", "UP", "swp1 comes up after apply"), ("leaf1", "ip -br link show swp5", "DOWN", "swp5, which is not configured, stays down"),
          ("leaf1", "nv config history", "apply-id", "the revision history is recorded")],
  qa=[("What is the difference between nv set and nv config apply?", "`nv set` only changes the pending configuration; `apply` activates it on the system.")])

U(id=4, level=1, area="Cumulus / NVUE", src="Day 3 U4 (Interface), Day 3 U2 (LLDP)", kind="RUN", lab="bootcamp", mins=15,
  title="Port admin up/down and LLDP neighbors",
  goal="Enable ports, view LLDP neighbors and shut a port administratively.",
  steps=["Start from the practice 01 state (`make solve P=01`).", "`lldpctl | head -30` on leaf1: find SysName spine3 and spine4.",
         "`nv set interface swp5 link state down; nv config apply`, then `ip -br link show swp5`."],
  base="p01-first-steps", wait=5,
  checks=[("leaf1", "lldpctl", r"SysName:\s+spine3", "LLDP sees spine3 on leaf1"),
          ("leaf1", "nv set interface swp5 link state down; nv config apply >/dev/null; ip -br link show swp5", "DOWN", "swp5 is admin down")],
  qa=[("Why is LLDP useful before any L3 configuration?", "It verifies that the physical cabling matches the plan (who is the neighbor on which port) before you blame a protocol.")])

U(id=5, level=1, area="Cumulus / NVUE", src="Day 3 U4 (Interface Configuration)", kind="RUN", lab="bootcamp", mins=15,
  title="IP addresses, loopback and ping",
  goal="Give addresses to the loopback and routed links, then test with ping.",
  steps=["`make solve P=02`.", "On leaf1: `ip -br addr` (lo 172.16.100.1/32, swp1 172.16.13.1/24).", "`ping -c2 172.16.13.3` to spine3."],
  base="p02-basic-switch",
  checks=[("leaf1", "ip -br addr show lo", r"172\.16\.100\.1/32", "the loopback is configured"), ("leaf1", "ping -c 2 -W 2 172.16.13.3", r" 0% packet loss", "leaf1 reaches spine3")],
  qa=[("Why does the loopback use /32?", "A single stable host address for the router-id and VTEP source that does not depend on the state of one link.")])

U(id=6, level=1, area="Cumulus / NVUE", src="Day 3 U4 (link mtu)", kind="RUN", lab="bootcamp", mins=15,
  title="MTU and jumbo ping with DF",
  goal="Prove the MTU limit with a don't-fragment ping.",
  steps=["`make solve P=02` (swp1 has MTU 9000).", "`ping -M do -s 8972 172.16.13.3` succeeds.", "`ping -M do -s 8973 172.16.13.3` fails (message too long)."],
  base="p02-basic-switch",
  checks=[("leaf1", "ping -c 1 -W 2 -M do -s 8972 172.16.13.3", r"1 received", "8972+28=9000 bytes pass"),
          ("leaf1", "ping -c 1 -W 2 -M do -s 8973 172.16.13.3", r"!1 received", "8973 exceeds MTU 9000 and is rejected")],
  qa=[("Where does the 28 come from?", "20 bytes of IP header + 8 bytes of ICMP header; ping payload + 28 = IP packet size.")])

U(id=7, level=1, area="Cumulus / NVUE", src="Day 3 U3 (nv config diff/history)", kind="RUN", lab="bootcamp", mins=10,
  title="nv config diff, detach and history",
  goal="Read the pending diff and discard it without touching the system.",
  steps=["`nv set interface swp3 ip address 10.3.3.1/24`.", "`nv config diff` (shows `- set:`).", "`nv config detach`, then `nv config diff` (empty)."],
  checks=[("leaf1", "nv set interface swp3 ip address 10.3.3.1/24; nv config diff", r"10\.3\.3\.1/24", "the diff shows the pending change"),
          ("leaf1", "nv config detach; nv config diff", r"!10\.3\.3\.1", "detach discards the pending change")],
  qa=[("What happens to the system after nv config detach?", "Nothing: detach only discards pending configuration that was not applied.")])

U(id=8, level=1, area="Cumulus / NVUE", src="Day 4 lab guide Practice 1 (patch/replace)", kind="RUN", lab="bootcamp", mins=15,
  title="nv config patch and replace with YAML",
  goal="Change the configuration from a YAML file, the usual route for automation.",
  steps=["Create `patch.yaml`: `- set: {interface: {swp3-4: {type: swp}}}`.", "`nv config patch patch.yaml`, then `nv config diff`.", "Note the range key `swp3-4`."],
  solution="echo '- set: {interface: {swp3-4: {type: swp}}}' > patch.yaml\nnv config patch patch.yaml\nnv config diff",
  checks=[("leaf1", "echo '- set: {interface: {swp3-4: {type: swp}}}' > /tmp/p.yaml; nv config patch /tmp/p.yaml; nv config diff; nv config detach", r"swp3-4", "the YAML patch produces a swp3-4 range diff")],
  qa=[("Why is YAML a good fit for automation?", "The configuration becomes data that templates can generate, Git can store and pipelines can apply idempotently.")])

U(id=9, level=1, area="Cumulus / NVUE", src="Day 4 lab guide Practice 1", kind="RUN", lab="bootcamp", mins=10,
  title="Factory state: nv config apply empty",
  goal="Return a switch to an empty configuration before starting a new lab.",
  steps=["Enable swp1: `nv set interface swp1; nv config apply`.", "`nvl reset` (equivalent to `nv config apply empty`).", "Make sure swp1 is DOWN again."],
  checks=[("leaf1", "nv set interface swp1; nv config apply >/dev/null; nvl reset >/dev/null; ip -br link show swp1", "DOWN", "after the reset swp1 is admin-down again")],
  qa=[("Why start from an empty configuration?", "Leftover configuration is a frequent cause of lab results that cannot be reproduced.")])

U(id=10, level=1, area="Routing", src="Day 4 U10 (FRR Protocol Stack)", kind="RUN", lab="bootcamp", mins=15,
  title="Reading routes: FRR table vs kernel",
  goal="Understand that FRR computes routes and installs them into the Linux kernel.",
  steps=["`make solve P=05`.", "On leaf1: `vtysh -c 'show ip route 172.16.28.0/24'` (Known via bgp).", "`ip route show 172.16.28.0/24` (same route in the kernel, IPv6 link-local next hop)."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route 172.16.28.0/24'", r'Known via "bgp"', "FRR knows the BGP route"), ("leaf1", "ip route show 172.16.28.0/24", r"inet6 fe80", "the kernel uses an IPv6 link-local next hop")],
  qa=[("Who fills the kernel routing table?", "zebra (part of FRR) installs the best route of each protocol into the kernel over netlink.")])

U(id=11, level=1, area="InfiniBand", src="Day 2 U2 (ibstat), hands-on P1", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: HCA identity with ibstat",
  goal="Read the HCA port status: state, LID, SM LID, GUID.",
  steps=["`make ib-up`, `make ib-shell`.", "`ibstat`: note State, Physical state, Base lid, SM lid."],
  checks=[("ib:", "ibstat", r"State: Active", "the port is Active"), ("ib:", "ibstat", r"Base lid: 5", "LID 5 assigned by the SM"), ("ib:", "ibstat", r"SM lid: 1", "the SM is at LID 1 (ufm01)")],
  qa=[("Who assigns the LID?", "The Subnet Manager during fabric initialization; the GUID is fixed at the factory.")])

U(id=12, level=1, area="InfiniBand", src="Day 2 hands-on P1-P2", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: inventory with ibhosts and ibswitches",
  goal="List every HCA and switch in the subnet.",
  steps=["`ibhosts`, `ibswitches`.", "Count them (17 HCAs including ufm01, 6 switches)."],
  checks=[("ib:", "ibhosts | wc -l", r"\b17\b", "17 channel adapters"), ("ib:", "ibswitches | wc -l", r"\b6\b", "6 switches (4 leaf, 2 spine)")],
  qa=[("Why 4 HCAs per server?", "Rail-optimized: each GPU/HCA connects to a different rail leaf.")])

U(id=13, level=1, area="InfiniBand", src="Day 2 U2 (GUID, LID, GID)", kind="RUN", lab="ib", mins=10,
  title="GUID, LID and GID: the three InfiniBand addresses",
  goal="Tell apart the L2 address (16-bit LID), the factory identity (64-bit GUID) and the L3 address (128-bit GID).",
  steps=["`ibstat`: note the Node GUID and the Base lid.", "The default GID = subnet prefix (fe80::) + Port GUID."],
  checks=[("ib:", "ibstat", r"Node GUID: 0x[0-9a-f]{16}", "64-bit Node GUID"), ("ib:", "ibstat", r"Port GUID: 0x[0-9a-f]{16}", "64-bit Port GUID")],
  qa=[("What is the default GID built from?", "The 64-bit subnet prefix (default fe80::) combined with the 64-bit Port GUID; it looks like an IPv6 address."),
      ("Who changes the LID and who the GUID?", "The LID is set by the SM and can change; the GUID is burned in by the vendor and persistent.")])

U(id=14, level=1, area="Storage", src="Day 1 U3 (Storage for AI)", kind="THEORY", mins=20,
  title="AI storage: NFS, parallel file system, object",
  goal="Choose the right kind of storage from the training access pattern.",
  steps=["Note the access pattern: data is read repeatedly and in random order; checkpoints are written periodically.", "Compare NFS, parallel/distributed FS and object storage."],
  solution="""NFS             : most common, simple, POSIX, enterprise features (snapshots, replication); good enough performance.
Parallel/dist FS: data spread over many controllers, dedicated client, InfiniBand support; best for large/parallel I/O.
Object          : scales from TB to PB easily, REST (S3) access, no directories; suits data lakes/archives.
HGX internal storage (about 30 TB NVMe) = performance cache, NOT long-term storage.""",
  qa=[("Why is read/re-read more important than write for training?", "The dataset is read every epoch in random order; write (checkpoints) becomes more important for large models."),
      ("When does metadata load peak?", "When the application starts and the first data is read.")])

U(id=15, level=1, area="Storage", src="Day 1 U3 (training workflow)", kind="CALC", mins=10,
  title="Checkpoint size and write time",
  goal="Estimate the checkpoint size of a 70-billion-parameter model and the time to write it to 20 GB/s storage.",
  steps=["Common assumption: bf16 weights 2 B + fp32 master weights 4 B + Adam optimizer (m, v in fp32) 8 B = 14 B per parameter.", "Size = parameters x 14 bytes; time = size / throughput."],
  calc="70e9*14/1e9", expect=980, tol=0.01, solution="size = 70e9 x 14 B = 980 GB; time at 20 GB/s = 980/20 = 49 seconds",
  qa=[("Why are checkpoints often written by rank 0 or split per rank?", "Writing from one rank loads a single path; splitting per rank uses the parallel bandwidth of the storage.")])

U(id=16, level=1, area="MIG", src="Day 1 U4 (MIG)", kind="CALC", mins=5,
  title="MIG: maximum GPU instances per system",
  goal="Compute the GPU instance limit of an 8-GPU system.",
  steps=["MIG supports up to 7 GPU instances per GPU.", "8 GPUs x 7 instances."],
  calc="8*7", expect=56, solution="8 x 7 = 56 GPU instances (as in the material: up to 56 GIs on DGX A100/H100)",
  qa=[("What isolation does MIG give?", "Every GI has its own compute and memory allocation so different jobs do not disturb each other.")])

U(id=17, level=1, area="BCM", src="Day 5 U1 (BCM Overview)", kind="THEORY", mins=15,
  title="Base Command Manager: head node, CMDaemon, image",
  goal="Explain the role of BCM in provisioning and managing the cluster.",
  steps=["Draw the head node, compute node, CMDaemon, database, cmsh, Base View.", "Explain how a node is provisioned from a software image."],
  solution="""Head node     : runs the main CMDaemon and the cluster database (node names, IPs, MACs); central LDAP.
Compute node  : runs a lightweight CMDaemon; talks SSL-encrypted with the head node.
Admin tools   : Base View (GUI) and cmsh (management shell).
Software image: a directory holding a full Linux filesystem = blueprint of a node; nodes are synchronized with the image on reboot.
Node category : a group of nodes sharing the same configuration.""",
  qa=[("What is the benefit of software image + category?", "One change in the image/category propagates to many nodes and prevents server drift.")])

U(id=18, level=1, area="Kubernetes", src="Day 5 U5.2 (Kubernetes Overview)", kind="THEORY", mins=15,
  title="Kubernetes: node, pod, namespace, job",
  goal="Know the basic Kubernetes objects and the control plane components.",
  steps=["Name the components: kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy.", "Tell Pod, Job, Deployment, DaemonSet, Namespace and Service apart."],
  solution="""Pod       : one or more containers sharing networking/storage.
Job       : runs a pod to completion (good for batch training).
Deployment: keeps the number of pod replicas running.
DaemonSet : one pod replica on every node (e.g. monitoring agent, drivers).
Namespace : isolated environment for multi-tenancy, can get a resource quota.
Service   : networking (ClusterIP, NodePort, LoadBalancer).""",
  qa=[("Who picks the node for a pod?", "kube-scheduler, based on resource requests (e.g. 1 GPU) and the nodes that qualify.")])

U(id=19, level=1, area="Control Plane", src="Day 1 outline (K8s vs Slurm), Day 5", kind="THEORY", mins=10,
  title="Slurm vs Kubernetes for AI workloads",
  goal="Pick the right workload manager.",
  steps=["List the workload characteristics: alternating multi-node batch, inference services, MLOps."],
  solution="""Slurm: batch job queue for HPC/multi-node training, allocation-based scheduling.
Kubernetes: services/MLOps, inference, container-native; GPU Operator and Network Operator.
BCM can set up and manage both.""",
  qa=[("Can one cluster run both?", "Yes, by splitting nodes or by policy; BCM supports Slurm and Kubernetes configuration (and an auto scaler between them).")])

U(id=20, level=1, area="Security", src="Day 1 U2 (zero trust), Day 2 U5", kind="THEORY", mins=15,
  title="Security principles: zero trust and control plane isolation",
  goal="Name the security principles of the reference architecture and the mechanisms that implement the isolation.",
  steps=["List the challenges: multi-tenancy, a growing attack surface.", "Pair them with mechanisms: BF3, IB partitions, VNI, namespaces."],
  solution="""Zero trust        : infrastructure isolated from the tenant workload (BlueField-3, bare-metal-as-a-service).
Control plane      : separated from compute.
Network isolation  : InfiniBand through PKEY (and M_Key), Ethernet through VLAN/VNI/VRF.
Orchestration      : Kubernetes namespaces with quotas; RBAC and audit in BCM.""",
  qa=[("What is the difference between PKEY and M_Key?", "PKEY separates data traffic partitions; M_Key protects management access to InfiniBand ports/nodes.")])
