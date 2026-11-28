"""Level 4 - Advanced (071-090)."""
import os

from curriculum.api import U, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"
U1 = "clab-ncp-uc1-"
UC = "python3 %s/validation/usecases.py " % ROOT

U(id=71, level=4, area="InfiniBand", src="Day 2 U4 (UFM)", kind="THEORY", mins=25,
  title="UFM: architecture, features and HA",
  goal="Explain what UFM manages and how its high availability works.",
  steps=["Draw: UFM server, SM, SHARP aggregation manager, REST API, GUI, fabric.", "Name the main features and the deployment forms."],
  solution="""Function  : manages the Subnet Manager and SHARP services; automatic discovery, central device management, provisioning, software/FW upgrades.
Features  : fabric and cluster validation, network telemetry, traffic/performance/health monitoring, reports, comprehensive REST API, web GUI.
Forms     : software or appliance (1U, MLNX-OS); full management or monitoring-only mode.
HA        : at least two instances (an appliance pair) with heartbeat/synchronization (VIP, DRBD): one active, one standby.""",
  qa=[("Why manage the SM with UFM instead of standalone OpenSM?", "UFM adds a GUI, telemetry, events, topology compare and integrated HA; standalone OpenSM only provides the SM function."),
      ("What is SHARP?", "In-network aggregation: switches take part in the reduction to speed up collectives; managed by the Aggregation Manager.")])

U(id=72, level=4, area="InfiniBand", src="Day 2 U4 (UFM dashboard)", kind="THEORY", mins=25,
  title="UFM: traffic map, health and topology compare",
  goal="Read the UFM dashboard to find faulty devices and topology changes.",
  steps=["Study the traffic map tiers and the meaning of the BW vs CBW bars.", "Explain the master topology snapshot and the comparison reports."],
  solution="""Tier 1: traffic injected by all adapters.    Tier 2: edge switch -> core (leaf -> spine).
Tier 3: core -> edge switch (spine -> leaf).  Tier 4: edge switch -> adapter.
Green bar = bandwidth (%), red = congested bandwidth (CBW, %); min/average/max are shown.
Topology Compare: the master snapshot is stored as the reference (e.g. /opt/ufm/files/periodicTopo/master.topo); daily and custom reports compare the new state.
Health: system health logs, SM fabric logs, events filtered by severity/time/word; event thresholds and TTL are configurable.""",
  qa=[("Which tier shows a hot spot in the spines?", "Tiers 2 and 3 (leaf to spine and back); high red CBW means congestion there.")])

U(id=73, level=4, area="Security", src="Day 2 U5 (Partitions/PKEY)", kind="CALC", mins=15,
  title="PKEY: full and limited membership bit",
  goal="Extract the partition number and the membership from a 16-bit PKEY value.",
  steps=["The most significant bit (MSB) of the PKEY: 1 = full member, 0 = limited member.", "Partition number = the 15 low bits.", "PKEY 0x8001: full member of partition 0x0001."],
  calc="0x8001 & 0x7FFF", expect=1,
  solution="""Communication rules: full<->full yes; full<->limited yes; limited<->limited NO.
Example: 0xFFFF = default partition (0x7FFF) full; 0x7FFF = limited.
Use of limited: storage targets (initiators do not talk to each other), IPoIB management network.""",
  qa=[("Should the SM be full or limited?", "Full; other members are limited so they can only talk to the SM/target, not to each other."), ("Who enforces PKEY?", "The receiver at the link layer (HCA); the SM fills the port PKEY tables.")])

U(id=74, level=4, area="Security", src="Day 2 U5 (partitions.conf)", kind="RUN", lab="ib", fresh=True, mins=25,
  title="Configuring tenant partitions in OpenSM",
  goal="Write a partitions.conf for two tenants and load it into the SM (PKEY enforcement is not simulated).",
  steps=["Edit `/etc/opensm/partitions.conf` in the simulator container.", "Format: `<name>=<pkey>, ipoib : <portguid>=full, ...;`.", "`pkill -HUP opensm`; make sure the SM stays MASTER."],
  solution="""Default=0x7fff, ipoib : ALL=full;
tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;
tenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;""",
  pre=[("ibsim", "printf 'tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;\\ntenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;\\n' >> /etc/opensm/partitions.conf; pkill -HUP opensm; sleep 6")],
  checks=[("ibsim", "grep -c tenant_ /etc/opensm/partitions.conf", r"^2$", "two tenant partitions are written"), ("ib:", "sminfo", r"SMINFO_MASTER", "the SM stays master after the reload")],
  qa=[("What does ipoib mean in a partition definition?", "A flag that makes the SM create the IPoIB multicast group for that partition."), ("Why can't it be tested in the simulator?", "ibsim does not enforce PKEY on the data path and the SA refuses PKey table queries from untrusted requesters.")])

U(id=75, level=4, area="Design", src="Day 1 U2 (16.384 GPU)", kind="CALC", mins=10,
  title="Reference scale: 8 PODs x 2K rail",
  goal="Compute the total GPU count of the reference scale-out design.",
  steps=["One 2K rail POD = 2048 GPUs; scale = 8 PODs."],
  calc="8*2048", expect=16384, solution="8 x 2048 = 16,384 GPUs (as in the material: up to 16k GPUs)",
  qa=[("What is an SU?", "Scalable Unit: a repeated block of servers and leaves; one POD consists of 8 SUs.")])

U(id=76, level=4, area="AI fabric", src="Day 4 U12 (BFD), UC1", kind="RUN", lab="uc1", mins=25,
  title="Measured uplink failover with BFD",
  goal="Cut the active uplink while traffic runs and measure the outage.",
  steps=["`python3 validation/usecases.py uc1-failover`.", "Result: an outage of hundreds of ms."],
  timeout=90,
  checks=[("local", UC + "uc1-failover", r"outage ~(\d{1,3}|1\d{3}) ms", "outage <= 2 seconds (BFD)")],
  qa=[("How can it be made shorter?", "More aggressive BFD timers (e.g. 100 ms x 3) and fast local ECMP (prefix-independent convergence).")])

U(id=77, level=4, area="AI fabric", src="UC1", kind="RUN", lab="uc1", mins=25,
  title="Single spine failure and blast radius",
  goal="Shut all ports of spine1 and make sure every rail stays connected through spine2.",
  steps=["On spine1: `ip link set swp1..4 down`.", "Cross-rail ping still works.", "Leaf1 now has a single next hop."],
  pre=[("uc1:spine1", "for p in swp1 swp2 swp3 swp4; do ip link set $p down; done")], wait=8,
  checks=[("uc1:gpu1", "ping -c 3 -W 2 -I 10.1.1.1 10.2.2.1", r" 0% packet loss", "cross-rail stays alive"), ("uc1:leaf1", "ip route show 10.2.2.0/31", r"!swp9", "the next hop through spine1 (swp9) is gone from the kernel table")],
  post=[("uc1:spine1", "for p in swp1 swp2 swp3 swp4; do ip link set $p up; done")],
  qa=[("How much cross-rail capacity is left?", "Half (one of two spines); that is why the design keeps 1:1 oversubscription when healthy and monitors headroom.")])

U(id=78, level=4, area="AI fabric", src="UC1", kind="RUN", lab="uc1", mins=25,
  title="Single rail-leaf failure: blast radius per rail",
  goal="Shut every server port on leaf2 and see that only rail 2 is affected.",
  steps=["On leaf2: shut swp1-4 (server ports).", "Rail 1 keeps working; the rail 2 NICs are unreachable."],
  pre=[("uc1:leaf2", "for p in swp1 swp2 swp3 swp4; do ip link set $p down; done")], wait=5,
  checks=[("uc1:gpu1", "ping -c 3 -W 2 -I 10.1.1.1 10.1.2.1", r" 0% packet loss", "rail 1 is unaffected"), ("uc1:gpu1", "ping -c 3 -W 1 -I 10.1.1.1 10.2.2.1", r" 100% packet loss", "gpu2's rail 2 NIC is unreachable")],
  post=[("uc1:leaf2", "for p in swp1 swp2 swp3 swp4; do ip link set $p up; done")],
  qa=[("What is the failure benefit of rail-optimized design?", "Losing one leaf only reduces each server's bandwidth by 1/8 (one rail) instead of cutting the server off.")])

U(id=79, level=4, area="AI fabric", src="Day 5 Performance (MTU)", kind="RUN", lab="uc1", mins=20,
  title="End-to-end 9000-byte jumbo frames in the rail fabric",
  goal="Prove that MTU 9000 is consistent from the server across the leaf and the spine.",
  steps=["`ip route flush cache` (drop the PMTU cached from earlier tests).", "`ping -M do -s 8972 -I 10.1.1.1 10.2.2.1`.", "`-s 8973` fails at the source (above MTU 9000)."],
  checks=[("uc1:gpu1", "ip route flush cache; ping -c 2 -W 2 -M do -s 8972 -I 10.1.1.1 10.2.2.1", r" 0% packet loss", "9000 bytes pass cross-rail"), ("uc1:gpu1", "ping -c 1 -W 2 -M do -s 8973 -I 10.1.1.1 10.2.2.1", r"message too long|100% packet loss", "9001 bytes are rejected")],
  qa=[("What is the PMTU cache?", "The kernel stores the path MTU learned from an ICMP 'fragmentation needed' for several minutes; after the MTU is fixed, `ip route flush cache` makes sure the old value is gone."),
      ("Why must the MTU be consistent end to end?", "One hop with a small MTU drops DF packets or forces PMTUD and fragmentation that ruins RDMA/TCP performance.")])

U(id=80, level=4, area="Multi-tenant", src="UC2", kind="RUN", lab="bootcamp", mins=25,
  title="Tenant leak caused by a misconfigured port",
  goal="Show that one port in the wrong VLAN breaks tenant isolation.",
  steps=["Start from UC2 (`make uc UC=2 A=up`).", "On leaf2 move swp9 (tenant B) to VLAN 100 (tenant A).", "host1 can now reach host4."],
  base="uc2-tenancy", wait=20,
  checks=[("local", "docker exec %sleaf2 sh -c 'nv set interface swp9 bridge domain br_default access 100; nv config apply >/dev/null'; sleep 4; docker exec %shost1 ping -c 3 -W 2 192.168.1.14" % (B, B), r" 0% packet loss", "the tenant isolation leaks")],
  qa=[("How do you prevent it?", "A single source of truth (IaC), automatic validation after changes, and auditing port configuration against the tenant inventory.")])

U(id=81, level=4, area="EVPN", src="Day 4 U15", kind="RUN", lab="bootcamp", mins=20,
  title="EVPN ARP/ND suppression",
  goal="Reduce ARP flooding in the overlay with suppression on the VTEP.",
  steps=["`make solve P=06`, then `nv set nve vxlan arp-nd-suppress on` on both leaves.", "`bridge -d link show dev vxlan10`: neigh_suppress on."],
  base="p06-vxlan-evpn", setup={"leaf1": ["nv set nve vxlan arp-nd-suppress on"], "leaf2": ["nv set nve vxlan arp-nd-suppress on"]}, wait=20,
  checks=[("leaf1", "bridge -d link show dev vxlan10", r"neigh_suppress on", "neigh_suppress is active on vxlan10"), ("host1", "ping -c 2 -W 2 172.16.10.28", r" 0% packet loss", "connectivity stays normal")],
  qa=[("How does suppression work?", "The VTEP answers ARP from the neighbor table built from EVPN Type-2 so requests are not flooded to every VTEP.")])

U(id=82, level=4, area="EVPN", src="Day 4 U16-U17", kind="RUNVRF", lab="bootcamp", mins=40,
  title="Symmetric routing: VRF and L3 VNI",
  goal="Distributed inter-subnet routing with an anycast gateway and one transit VNI per tenant.",
  steps=["`make solve P=07` (needs a kernel with VRF).", "host1 -> host4 through the two VRR gateways.", "`show evpn vni`: VNI 4001 of type L3."],
  base="p07-symmetric-routing", wait=30, hosts={"host4": "ping -c 1 -W 2 172.16.20.254 >/dev/null 2>&1; true", "host1": "ping -c 1 -W 2 172.16.10.254 >/dev/null 2>&1; true"},
  checks=[("leaf1", "vtysh -c 'show evpn vni'", r"4001\s+L3", "L3 VNI 4001"), ("host1", "ping -c 2 -W 2 172.16.20.29", r" 0% packet loss", "symmetric routing host1 -> host4")],
  qa=[("What is the difference between symmetric and asymmetric?", "Symmetric: both ingress and egress route through the L3 VNI so leaves do not need every subnet; asymmetric: only the ingress routes.")])

U(id=83, level=4, area="EVPN", src="Day 4 U16", kind="RUNVRF", lab="bootcamp", mins=40,
  title="Type-5 routes and tenant prefix advertisement",
  goal="Advertise tenant prefixes (not only host /32s) through EVPN Type-5.",
  steps=["Start from P07; add `redistribute connected` to the VRF NVIDIA.", "`show bgp l2vpn evpn route type prefix`."],
  base="p07-symmetric-routing", wait=30,
  setup={"leaf1": ["nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on"], "leaf2": ["nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on"]},
  checks=[("leaf1", "vtysh -c 'show bgp l2vpn evpn route type prefix'", r"\[5\]", "Type-5 routes are shown")],
  qa=[("When is Type-5 needed?", "For subnets behind a router/VRF or an external default route, which are not learned through MAC/IP Type-2.")])

U(id=84, level=4, area="BCM", src="Day 5 U2 (Roles, overlay)", kind="CALC", mins=15,
  title="BCM: priority of node vs category vs overlay roles",
  goal="Decide which role applies when there are roles from the category (250), an overlay (500 default) and the node (750).",
  steps=["A role at category level has a fixed priority of 250; at node level a fixed 750.", "An overlay uses 0-1000 except 250 and 750; the default is 500.", "The highest priority wins."],
  calc="max(250, 500, 750)", expect=750, solution="A role assigned directly to the node (750) beats the default overlay (500) and the category role (250).",
  qa=[("Can an overlay have priority 750?", "No: 250 and 750 are forbidden for overlays so they are not ambiguous with category and node roles.")])

U(id=85, level=4, area="BCM", src="Day 5 U3 (Monitoring)", kind="DRILL", mins=25,
  title="Drill: BCM monitoring, triggers and actions",
  goal="Understand the chain data producer -> measurable -> trigger -> action (not executed: there is no BCM).",
  steps=["Build an example: CPU temperature >= 100 C triggers a node power off."],
  drill=[("# komponen", "Data producer (sampling), measurable (metric, health check PASS/FAIL/UNKNOWN, enumeration), consolidator (day/hour/week average), trigger (true/false expression), action (script)."),
         ("# severity", "0 debug/info, 10 notice, 20 warning, 30 error, 40 alert; triggers are also monitored for flapping."),
         ("# action contoh", "PowerOn, PowerOff, PowerReset, Drain, Undrain, Reboot, Shutdown, ImageUpdate, Event, killprocess, remount, testaction, e-mail to admins."),
         ("[bcm-head1]% monitoring setup use ldap\n[bcm-head1->monitoring->setup[ldap]]% set disabled yes\n[...]% commit", "Disables the ldap health check through cmsh.")],
  qa=[("What is flapping?", "A measurable that goes above and below the threshold repeatedly in a short time; BCM raises a flapping alert.")])

U(id=86, level=4, area="BCM", src="Day 5 U4 (User management)", kind="DRILL", mins=25,
  title="Drill: internal and external LDAP users",
  goal="Manage users in BCM and understand external LDAP integration (not executed).",
  steps=["Write the commands to create and delete a user in cmsh.", "List the requirements for external LDAP integration."],
  drill=[("[root@bcm10 ~]# cmsh\n[bcm10]% user\n[bcm10->user]% add testuser\n[bcm10->user*[testuser*]]% commit", "Create a user; a password is required before the user can log in."),
         ("[bcm10->user]% remove -d testuser; commit", "Delete a user (option -d)."),
         ("# LDAP eksternal", "Port 636 on the head node ShoreWall must be open; the head node and external nodes must resolve each other; the ldap health check is modified (permanent user) or disabled; LDAP clients point straight to the external server for small clusters, replication (provider -> consumer) for large ones; ports 389/689 open.")],
  qa=[("Why replicate LDAP for large clusters?", "It reduces traffic to the external server and keeps logins working when the external server is hard to reach.")])

U(id=87, level=4, area="Kubernetes", src="Day 5 U5.2 (namespace quota, GPU)", kind="RUN", lab="bootcamp", mins=25,
  title="Kubernetes manifest: a 1-GPU Pod and a namespace quota",
  goal="Write a Pod that requests 1 GPU and a namespace ResourceQuota, with the skeleton validated automatically.",
  steps=["Pod: CUDA image, command nvidia-smi, `resources.limits.nvidia.com/gpu: 1`.", "Namespace tenant-a with a ResourceQuota `requests.nvidia.com/gpu: \"4\"`."],
  solution="""apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}""",
  checks=[("leaf1", """cat > /tmp/k.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}
EOF
python3 - <<'PY'
import yaml
docs = list(yaml.safe_load_all(open('/tmp/k.yaml')))
kinds = [d['kind'] for d in docs]
assert kinds == ['Namespace', 'ResourceQuota', 'Pod'], kinds
pod = docs[2]
assert pod['spec']['containers'][0]['resources']['limits']['nvidia.com/gpu'] == 1
assert docs[1]['spec']['hard']['requests.nvidia.com/gpu'] == '4'
assert all(d['metadata'].get('namespace', 'tenant-a') == 'tenant-a' for d in docs[1:])
print('VALID', kinds)
PY""", r"VALID", "the Namespace/ResourceQuota/Pod manifest is valid")],
  qa=[("What makes a pod fail to start when the quota is exhausted?", "The ResourceQuota rejects pods that exceed the namespace's total GPU requests; the pod is rejected at admission.")])

U(id=88, level=4, area="Kubernetes", src="Day 5 U5.2 (GPU and Network Operator)", kind="THEORY", mins=20,
  title="GPU Operator and Network Operator",
  goal="Explain the components the operators install so pods can use GPUs and RDMA NICs (a general summary; compare with the slides).",
  steps=["List the components per operator.", "Explain what changes when a node is added."],
  solution="""GPU Operator    : automates the NVIDIA driver, container toolkit, device plugin (resource nvidia.com/gpu), DCGM exporter, feature discovery, MIG manager.
Network Operator: automates the MOFED driver, RDMA/SR-IOV device plugin, secondary CNI (e.g. Multus) so pods get an RDMA interface.
New node        : the operator installs the components on nodes labelled GPU/NIC automatically.""",
  qa=[("Why use an operator instead of installing drivers by hand?", "Consistent versions, coordinated upgrades and self-healing through the Kubernetes controller pattern.")])

U(id=89, level=4, area="Slurm", src="Day 1 outline (Slurm), Day 5", kind="DRILL", mins=25,
  title="Drill: multi-node GPU job with Slurm",
  goal="Write an sbatch script for 2 nodes x 8 GPUs (a general summary; not executed: there is no Slurm).",
  steps=["Decide the nodes, tasks per node and GPUs per node.", "Submit with sbatch and watch with squeue."],
  drill=[("#!/bin/bash\n#SBATCH --nodes=2\n#SBATCH --ntasks-per-node=8\n#SBATCH --gres=gpu:8\n#SBATCH --time=01:00:00\nsrun python train.py", "Two nodes, one task per GPU, 8 GPUs per node through gres."),
         ("sbatch job.sh\nsqueue -u $USER\nsinfo -N -l", "Submit the job, see the queue, see the node status."), ("scancel <jobid>", "Cancel a job.")],
  qa=[("Why one task per GPU?", "Every framework rank (e.g. PyTorch DDP) owns one GPU; srun spreads the ranks across all GPUs.")])

U(id=90, level=4, area="Performance", src="Day 5 Basic Performance Training", kind="DRILL", mins=30,
  title="Drill: benchmark discipline (NUMA, core isolation, hugepages)",
  goal="Prepare the benchmark environment so results come close to line rate (not executed: there is no NIC/GPU).",
  steps=["Pick cores on the same NUMA node as the NIC.", "Isolate cores from the OS scheduler.", "Allocate hugepages to reduce memory overhead."],
  drill=[("taskset -c 10 ib_write_bw -d mlx5_2 ...", "Pins the process to core 10 on NUMA 0 (the CX7 NIC sits on NUMA 0: cores 0-51,104-155)."),
         ('grubby --update-kernel=ALL --args="isolcpus=20-30,40-45 nohz_full=20-30,40-45 rcu_nocbs=20-30,40-45"', "Takes the cores out of general scheduling so they are fully available to the benchmark."),
         ('grubby --update-kernel=ALL --args="default_hugepagesz=1G hugepagesz=1G hugepages=80"', "Reserves 80 hugepages of 1 GB: large-block memory allocation, fewer page table entries."),
         ("dmidecode | grep -i 'Configured Mem'", "Checks the DIMMs and their speed: TCP tests need a lot of memory bandwidth.")],
  qa=[("Why does NUMA matter?", "Memory/NIC access across NUMA nodes is slower; pin the process to the NUMA node where the NIC is installed."), ("When is a benchmark CPU-bound?", "TCP, message rate and medium-size RDMA bandwidth: the CPU does a lot of work per packet.")])
