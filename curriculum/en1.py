"""English overlay, level 1 (001-020)."""
from curriculum.api import E

E(1, title="NCP HGX cluster map: components and networks",
  goal="Name the components of the NCP HGX H100 reference architecture and the role of each network: the mental map for every following use case.",
  steps=["Draw on paper: HGX compute node, leaf, spine, storage, management switch.", "Name each network: E-W compute, N-S tenant/in-band, high-speed storage, outer ring (data lake), out-of-band.",
         "Write the technology and purpose of each, then compare with the solution."],
  solution="""E-W compute fabric : InfiniBand NDR (QM9790), 8 rails, non-blocking fat tree; 8 ConnectX-7 per HGX (one per GPU)
N-S tenant access  : Ethernet (SN5600), BlueField-3 2x200GbE per HGX; also carries high-performance storage
High-speed storage : storage converged with tenant access (or a separate fabric)
Outer ring storage : data lake / raw data, minimal requirements
Out-of-band mgmt   : 1GbE, monitors and manages every DC device
Reference scale    : 2K-rail POD, 8 SU per POD, up to 16,384 GPUs (8 PODs x 2K)""",
  qa=[("Why are the compute fabric and the storage/in-band networks separate?", "So compute performance is not disturbed by storage/tenant traffic and security isolation is easier (the reference architecture calls for independent storage and in-band fabrics for maximum performance)."),
      ("What is the role of BlueField-3 in every HGX?", "A DPU for storage/in-band: it offloads and accelerates storage, enables zero-trust bare-metal-as-a-service and separates the infrastructure from the tenant workload.")])

E(2, title="GPU vs CPU and the AI, HPC and graphics use cases",
  goal="Explain why AI/HPC runs on GPUs and why the network becomes part of compute performance.",
  steps=["Compare CPU (few complex cores) with GPU (thousands of simple cores) for matrix operations.", "Name the three use case groups: graphics, AI, HPC.", "Explain why one node is not enough for large models."],
  solution="""CPU: complex instructions, few cores. GPU: simple instructions, far more cores, data processed in parallel.
AI/HPC: the workload is too large for one node -> spread over many nodes -> GPU-to-GPU communication (collectives) becomes the bottleneck -> the network decides performance.""",
  qa=[("Why does the inter-node network affect training time?", "Every iteration the GPUs exchange gradients (all-reduce). If the network is slow or congested the GPUs wait and utilization drops.")])

E(3, title="Lab orientation: the nv set, diff, apply cycle",
  goal="Run the basic NVUE cycle: change the pending configuration, view the diff, apply it, and see the result in Linux.",
  steps=["`make shell N=leaf1`.", "Type `nv set system hostname leaf1` and `nv set interface swp1-2`.", "`nv config diff`, then `nv config apply`.", "`ip -br link` (swp1-2 UP) and `nv config history`."],
  checks=["swp1 comes up after apply", "swp5, which is not configured, stays down", "the revision history is recorded"],
  qa=[("What is the difference between nv set and nv config apply?", "`nv set` only changes the pending configuration; `apply` activates it on the system.")])

E(4, title="Port admin up/down and LLDP neighbors",
  goal="Enable ports, view LLDP neighbors and shut a port administratively.",
  steps=["Start from the practice 01 state (`make solve P=01`).", "`lldpctl | head -30` on leaf1: find SysName spine3 and spine4.", "`nv set interface swp5 link state down; nv config apply`, then `ip -br link show swp5`."],
  checks=["LLDP sees spine3 on leaf1", "swp5 is admin down"],
  qa=[("Why is LLDP useful before any L3 configuration?", "It verifies that the physical cabling matches the plan (who is the neighbor on which port) before you blame a protocol.")])

E(5, title="IP addresses, loopback and ping",
  goal="Give addresses to the loopback and routed links, then test with ping.",
  steps=["`make solve P=02`.", "On leaf1: `ip -br addr` (lo 172.16.100.1/32, swp1 172.16.13.1/24).", "`ping -c2 172.16.13.3` to spine3."],
  checks=["the loopback is configured", "leaf1 reaches spine3"],
  qa=[("Why does the loopback use /32?", "A single stable host address for the router-id and VTEP source that does not depend on the state of one link.")])

E(6, title="MTU and jumbo ping with DF",
  goal="Prove the MTU limit with a don't-fragment ping.",
  steps=["`make solve P=02` (swp1 has MTU 9000).", "`ping -M do -s 8972 172.16.13.3` succeeds.", "`ping -M do -s 8973 172.16.13.3` fails (message too long)."],
  checks=["8972+28=9000 bytes pass", "8973 exceeds MTU 9000 and is rejected"],
  qa=[("Where does the 28 come from?", "20 bytes of IP header + 8 bytes of ICMP header; ping payload + 28 = IP packet size.")])

E(7, title="nv config diff, detach and history",
  goal="Read the pending diff and discard it without touching the system.",
  steps=["`nv set interface swp3 ip address 10.3.3.1/24`.", "`nv config diff` (shows `- set:`).", "`nv config detach`, then `nv config diff` (empty)."],
  checks=["the diff shows the pending change", "detach discards the pending change"],
  qa=[("What happens to the system after nv config detach?", "Nothing: detach only discards pending configuration that was not applied.")])

E(8, title="nv config patch and replace with YAML",
  goal="Change the configuration from a YAML file, the usual route for automation.",
  steps=["Create `patch.yaml`: `- set: {interface: {swp3-4: {type: swp}}}`.", "`nv config patch patch.yaml`, then `nv config diff`.", "Note the range key `swp3-4`."],
  checks=["the YAML patch produces a swp3-4 range diff"],
  qa=[("Why is YAML a good fit for automation?", "The configuration becomes data that templates can generate, Git can store and pipelines can apply idempotently.")])

E(9, title="Factory state: nv config apply empty",
  goal="Return a switch to an empty configuration before starting a new lab.",
  steps=["Enable swp1: `nv set interface swp1; nv config apply`.", "`nvl reset` (equivalent to `nv config apply empty`).", "Make sure swp1 is DOWN again."],
  checks=["after the reset swp1 is admin-down again"],
  qa=[("Why start from an empty configuration?", "Leftover configuration is a frequent cause of lab results that cannot be reproduced.")])

E(10, title="Reading routes: FRR table vs kernel",
  goal="Understand that FRR computes routes and installs them into the Linux kernel.",
  steps=["`make solve P=05`.", "On leaf1: `vtysh -c 'show ip route 172.16.28.0/24'` (Known via bgp).", "`ip route show 172.16.28.0/24` (same route in the kernel, IPv6 link-local next hop)."],
  checks=["FRR knows the BGP route", "the kernel uses an IPv6 link-local next hop"],
  qa=[("Who fills the kernel routing table?", "zebra (part of FRR) installs the best route of each protocol into the kernel over netlink.")])

E(11, title="InfiniBand: HCA identity with ibstat",
  goal="Read the HCA port status: state, LID, SM LID, GUID.",
  steps=["`make ib-up`, `make ib-shell`.", "`ibstat`: note State, Physical state, Base lid, SM lid."],
  checks=["the port is Active", "LID 5 assigned by the SM", "the SM is at LID 1 (ufm01)"],
  qa=[("Who assigns the LID?", "The Subnet Manager during fabric initialization; the GUID is fixed at the factory.")])

E(12, title="InfiniBand: inventory with ibhosts and ibswitches",
  goal="List every HCA and switch in the subnet.",
  steps=["`ibhosts`, `ibswitches`.", "Count them (17 HCAs including ufm01, 6 switches)."],
  checks=["17 channel adapters", "6 switches (4 leaf, 2 spine)"],
  qa=[("Why 4 HCAs per server?", "Rail-optimized: each GPU/HCA connects to a different rail leaf.")])

E(13, title="GUID, LID and GID: the three InfiniBand addresses",
  goal="Tell apart the L2 address (16-bit LID), the factory identity (64-bit GUID) and the L3 address (128-bit GID).",
  steps=["`ibstat`: note the Node GUID and the Base lid.", "The default GID = subnet prefix (fe80::) + Port GUID."],
  checks=["64-bit Node GUID", "64-bit Port GUID"],
  qa=[("What is the default GID built from?", "The 64-bit subnet prefix (default fe80::) combined with the 64-bit Port GUID; it looks like an IPv6 address."),
      ("Who changes the LID and who the GUID?", "The LID is set by the SM and can change; the GUID is burned in by the vendor and persistent.")])

E(14, title="AI storage: NFS, parallel file system, object",
  goal="Choose the right kind of storage from the training access pattern.",
  steps=["Note the access pattern: data is read repeatedly and in random order; checkpoints are written periodically.", "Compare NFS, parallel/distributed FS and object storage."],
  solution="""NFS             : most common, simple, POSIX, enterprise features (snapshots, replication); good enough performance.
Parallel/dist FS: data spread over many controllers, dedicated client, InfiniBand support; best for large/parallel I/O.
Object          : scales from TB to PB easily, REST (S3) access, no directories; suits data lakes/archives.
HGX internal storage (about 30 TB NVMe) = performance cache, NOT long-term storage.""",
  qa=[("Why is read/re-read more important than write for training?", "The dataset is read every epoch in random order; write (checkpoints) becomes more important for large models."),
      ("When does metadata load peak?", "When the application starts and the first data is read.")])

E(15, title="Checkpoint size and write time",
  goal="Estimate the checkpoint size of a 70-billion-parameter model and the time to write it to 20 GB/s storage.",
  steps=["Common assumption: bf16 weights 2 B + fp32 master weights 4 B + Adam optimizer (m, v in fp32) 8 B = 14 B per parameter.", "Size = parameters x 14 bytes; time = size / throughput."],
  solution="size = 70e9 x 14 B = 980 GB; time at 20 GB/s = 980/20 = 49 seconds",
  qa=[("Why are checkpoints often written by rank 0 or split per rank?", "Writing from one rank loads a single path; splitting per rank uses the parallel bandwidth of the storage.")])

E(16, title="MIG: maximum GPU instances per system",
  goal="Compute the GPU instance limit of an 8-GPU system.",
  steps=["MIG supports up to 7 GPU instances per GPU.", "8 GPUs x 7 instances."],
  solution="8 x 7 = 56 GPU instances (as in the material: up to 56 GIs on DGX A100/H100)",
  qa=[("What isolation does MIG give?", "Every GI has its own compute and memory allocation so different jobs do not disturb each other.")])

E(17, title="Base Command Manager: head node, CMDaemon, image",
  goal="Explain the role of BCM in provisioning and managing the cluster.",
  steps=["Draw the head node, compute node, CMDaemon, database, cmsh, Base View.", "Explain how a node is provisioned from a software image."],
  solution="""Head node     : runs the main CMDaemon and the cluster database (node names, IPs, MACs); central LDAP.
Compute node  : runs a lightweight CMDaemon; talks SSL-encrypted with the head node.
Admin tools   : Base View (GUI) and cmsh (management shell).
Software image: a directory holding a full Linux filesystem = blueprint of a node; nodes are synchronized with the image on reboot.
Node category : a group of nodes sharing the same configuration.""",
  qa=[("What is the benefit of software image + category?", "One change in the image/category propagates to many nodes and prevents server drift.")])

E(18, title="Kubernetes: node, pod, namespace, job",
  goal="Know the basic Kubernetes objects and the control plane components.",
  steps=["Name the components: kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy.", "Tell Pod, Job, Deployment, DaemonSet, Namespace and Service apart."],
  solution="""Pod       : one or more containers sharing networking/storage.
Job       : runs a pod to completion (good for batch training).
Deployment: keeps the number of pod replicas running.
DaemonSet : one pod replica on every node (e.g. monitoring agent, drivers).
Namespace : isolated environment for multi-tenancy, can get a resource quota.
Service   : networking (ClusterIP, NodePort, LoadBalancer).""",
  qa=[("Who picks the node for a pod?", "kube-scheduler, based on resource requests (e.g. 1 GPU) and the nodes that qualify.")])

E(19, title="Slurm vs Kubernetes for AI workloads",
  goal="Pick the right workload manager.",
  steps=["List the workload characteristics: alternating multi-node batch, inference services, MLOps."],
  solution="Slurm: batch job queue for HPC/multi-node training, allocation-based scheduling.\nKubernetes: services/MLOps, inference, container-native; GPU Operator and Network Operator.\nBCM can set up and manage both.",
  qa=[("Can one cluster run both?", "Yes, by splitting nodes or by policy; BCM supports Slurm and Kubernetes configuration (and an auto scaler between them).")])

E(20, title="Security principles: zero trust and control plane isolation",
  goal="Name the security principles of the reference architecture and the mechanisms that implement the isolation.",
  steps=["List the challenges: multi-tenancy, a growing attack surface.", "Pair them with mechanisms: BF3, IB partitions, VNI, namespaces."],
  solution="""Zero trust        : infrastructure isolated from the tenant workload (BlueField-3, bare-metal-as-a-service).
Control plane      : separated from compute.
Network isolation  : InfiniBand through PKEY (and M_Key), Ethernet through VLAN/VNI/VRF.
Orchestration      : Kubernetes namespaces with quotas; RBAC and audit in BCM.""",
  qa=[("What is the difference between PKEY and M_Key?", "PKEY separates data traffic partitions; M_Key protects management access to InfiniBand ports/nodes.")])
