"""Level 2 - Basic (021-045)."""
from curriculum.api import U, H

B = "clab-ncp-bootcamp-"
GW = "; ip route replace 172.16.0.0/16 via %s dev eth2"

U(id=21, level=2, area="Layer 2", src="Day 3 U5 (VLAN-aware bridge)", kind="RUN", lab="bootcamp", mins=15,
  title="VLAN access port and isolation",
  goal="Separate two hosts on one switch with different VLANs, then join them by changing the port VLAN.",
  steps=["On leaf1: `nv set bridge domain br_default vlan 10,20`; swp8 access 10, swp9 access 20; apply.",
         "host1 192.168.5.1/24 and host2 192.168.5.2/24: ping fails (different VLANs).",
         "Move swp9 to VLAN 10, apply, wait for STP (~8 seconds): ping works."],
  setup={"leaf1": ["nv set bridge domain br_default vlan 10,20", "nv set interface swp8 bridge domain br_default access 10", "nv set interface swp9 bridge domain br_default access 20"]},
  hosts={"host1": H("192.168.5.1/24"), "host2": H("192.168.5.2/24")}, wait=10,
  checks=[("host1", "ping -c 2 -W 1 192.168.5.2", r" 100% packet loss", "different VLANs: host1 cannot reach host2"),
          ("leaf1", "nv set interface swp9 bridge domain br_default access 10; nv config apply >/dev/null; sleep 10; ping -c1 -W1 127.0.0.1 >/dev/null; echo done", "done", "move swp9 to VLAN 10"),
          ("host1", "ping -c 2 -W 2 192.168.5.2", r" 0% packet loss", "same VLAN: host1 reaches host2")],
  qa=[("What does access port mean?", "A port that carries one VLAN untagged (PVID/untagged) to a host.")])

U(id=22, level=2, area="Layer 2", src="Day 3 U5 (trunk and native VLAN)", kind="RUN", lab="bootcamp", mins=20,
  title="Trunk between switches and the native VLAN",
  goal="Carry two VLANs over a single trunk link between the leaves.",
  steps=["leaf1 and leaf2: VLAN 10,20; swp8 access 10, swp9 access 20; swp5 `bridge domain br_default` (trunk).", "host1 and host3 in VLAN 10 (192.168.10.x); host2 and host4 in VLAN 20 (192.168.20.x).", "`bridge vlan show dev swp5`: VLAN 10 and 20 tagged, VLAN 1 untagged."],
  setup={n: ["nv set bridge domain br_default vlan 10,20", "nv set interface swp5 bridge domain br_default", "nv set interface swp8 bridge domain br_default access 10", "nv set interface swp9 bridge domain br_default access 20"] for n in ("leaf1", "leaf2")},
  hosts={"host1": H("192.168.10.1/24"), "host3": H("192.168.10.3/24"), "host2": H("192.168.20.2/24"), "host4": H("192.168.20.4/24")}, wait=10,
  checks=[("leaf1", "bridge vlan show dev swp5", r"10.*20", "swp5 carries VLAN 10 and 20"), ("host1", "ping -c 2 -W 2 192.168.10.3", r" 0% packet loss", "VLAN 10 crosses the trunk"),
          ("host2", "ping -c 2 -W 2 192.168.20.4", r" 0% packet loss", "VLAN 20 crosses the trunk")],
  qa=[("What is the native VLAN?", "The VLAN carried untagged on a trunk (VLAN 1 by default on Cumulus).")])

U(id=23, level=2, area="Layer 2", src="Day 3 U7 (STP)", kind="RUN", lab="bootcamp", mins=15,
  title="STP: choosing the root bridge",
  goal="Make spine3 the root bridge with a low priority.",
  steps=["`make solve P=03` (spine3 priority 4096).", "On spine3: compare `root_id` and `bridge_id` in `/sys/class/net/br_default/bridge/`."],
  base="p03-vlans-trunking", wait=10,
  checks=[("spine3", '[ "$(cat /sys/class/net/br_default/bridge/root_id)" = "$(cat /sys/class/net/br_default/bridge/bridge_id)" ] && echo ROOT', "ROOT", "spine3 is the root bridge")],
  qa=[("How is the root chosen?", "The lowest Bridge ID wins (priority, then MAC); priority is set in multiples of 4096.")])

U(id=24, level=2, area="Layer 2", src="Day 3 U7 (STP)", kind="RUN", lab="bootcamp", mins=15,
  title="STP: blocked ports break the loop",
  goal="Prove that a ring L2 topology is safe because some port is blocked.",
  steps=["`make solve P=03`.", "Count `state blocking` ports on all switches: `bridge link show`.", "Ping host1 to host3 still works."],
  base="p03-vlans-trunking", wait=12,
  checks=[("local", "for n in leaf1 leaf2 spine3 spine4; do docker exec %s$n bridge link show; done | grep -c 'state blocking'" % B, r"^[1-9]", "at least one port is blocking"),
          ("host1", "ping -c 2 -W 2 172.16.2.3", r" 0% packet loss", "traffic still flows without a broadcast storm")],
  qa=[("What is the risk of an L2 loop without STP?", "A broadcast storm: frames circle forever without a TTL and saturate CPU/links within seconds.")])

U(id=25, level=2, area="Layer 2", src="Day 3 U6 (Bonds)", kind="RUN", lab="bootcamp", mins=15,
  title="LACP bond between the leaves",
  goal="Combine two links into one 802.3ad bond and verify LACP negotiation.",
  steps=["`make solve P=04b`.", "`cat /proc/net/bonding/bond56`: both slaves up, Partner Mac Address filled in."],
  base="p04b-bond-lacp", wait=10,
  checks=[("leaf1", "cat /proc/net/bonding/bond56", r"Slave Interface: swp5.*Slave Interface: swp6", "two slaves swp5 and swp6"),
          ("leaf1", "cat /proc/net/bonding/bond56", r"!Partner Mac Address: 00:00:00:00:00:00", "LACP learned the partner MAC"), ("host1", "ping -c 2 -W 2 172.16.2.3", r" 0% packet loss", "traffic crosses the bond")],
  qa=[("Why is LACP safer than static mode?", "The negotiation detects miswiring and partners that do not support it before any traffic is sent.")])

U(id=26, level=2, area="Layer 2", src="Day 3 U6 (Bonds)", kind="RUN", lab="bootcamp", mins=15,
  title="Bond member failover",
  goal="Shut one bond link and make sure traffic is not interrupted.",
  steps=["`make solve P=04b`.", "Shut swp5 on leaf1: `ip link set swp5 down`.", "Ping host1-host3 still works over swp6."],
  base="p04b-bond-lacp", wait=10,
  checks=[("local", "docker exec %sleaf1 ip link set swp5 down; sleep 4; docker exec %shost1 ping -c 3 -W 2 172.16.2.3" % (B, B), r" 0% packet loss", "ping still passes with one link")],
  post=[("leaf1", "ip link set swp5 up")],
  qa=[("What is the bond bandwidth after one member dies?", "Half, but the connection survives; the layer3+4 hash moves flows to the remaining member.")])

U(id=27, level=2, area="Layer 2", src="Day 3 U6 (mode bond)", kind="RUN", lab="bootcamp", mins=15,
  title="Misconfiguration: LACP on one side, static on the other",
  goal="See the symptom of a bond mode mismatch: the LACP partner is never filled in.",
  steps=["`make solve P=04b`.", "On leaf2: `nv set interface bond56 bond mode static; nv config apply`.", "On leaf1: Partner Mac Address becomes 00:00:00:00:00:00."],
  base="p04b-bond-lacp", wait=10,
  checks=[("local", "docker exec %sleaf2 sh -c 'nv set interface bond56 bond mode static; nv config apply >/dev/null'; sleep 8; docker exec %sleaf1 cat /proc/net/bonding/bond56" % (B, B), r"Partner Mac Address: 00:00:00:00:00:00", "leaf1 does not get an LACP partner")],
  qa=[("How do you diagnose it in the field?", "Check Partner Mac and Aggregator ID in /proc/net/bonding; LACP active on one side with no reply means the peer does not speak LACP.")])

U(id=28, level=2, area="Layer 2/3", src="Day 4 U9 (SVI)", kind="RUN", lab="bootcamp", mins=20,
  title="SVI and inter-VLAN routing",
  goal="Create a gateway on the switch (SVI) so two VLANs can talk to each other.",
  steps=["leaf1: VLAN 2 (swp8) and VLAN 3 (swp9).", "`nv set interface vlan2 ip address 172.16.2.1/24` and vlan3 172.16.3.1/24.", "host1 172.16.2.11 gateway .1; host2 172.16.3.12 gateway .1; ping across VLANs."],
  setup={"leaf1": ["nv set bridge domain br_default vlan 2-3", "nv set interface swp8 bridge domain br_default access 2", "nv set interface swp9 bridge domain br_default access 3",
                   "nv set interface vlan2 ip address 172.16.2.1/24", "nv set interface vlan3 ip address 172.16.3.1/24"]},
  hosts={"host1": H("172.16.2.11/24") + GW % "172.16.2.1", "host2": H("172.16.3.12/24") + GW % "172.16.3.1"}, wait=10,
  checks=[("host1", "ping -c 2 -W 2 172.16.3.12", r" 0% packet loss", "inter-VLAN routing through the SVI"), ("leaf1", "ip -br addr show vlan2", r"172\.16\.2\.1/24", "SVI vlan2 holds the gateway")],
  qa=[("What is the difference between an SVI and a routed port?", "An SVI is the L3 interface of a VLAN on a bridge; a routed port is L3 directly on a physical port.")])

U(id=29, level=2, area="Layer 2/3", src="Day 4 U9 (VRR)", kind="RUN", lab="bootcamp", mins=15,
  title="VRR: virtual gateway with a shared MAC",
  goal="Make sure the host receives the same virtual MAC for the anycast gateway.",
  steps=["`make solve P=04`.", "From host1: `ping 172.16.2.254`, then `ip neigh show 172.16.2.254`.", "The MAC must be 00:00:5e:00:01:02."],
  base="p04-vrr", wait=12,
  checks=[("host1", "ping -c1 -W2 172.16.2.254 >/dev/null; ip neigh show 172.16.2.254", r"00:00:5e:00:01:02", "gateway MAC = VRR MAC")],
  qa=[("Why does the VRR gateway survive when one leaf dies?", "Both leaves hold the same virtual IP and MAC; the host sees no difference as long as it is attached to a live leaf.")])

U(id=30, level=2, area="Layer 2", src="Day 3 U5 (bridge)", kind="RUN", lab="bootcamp", mins=15,
  title="Bridge MAC table",
  goal="Read the MAC addresses the bridge has learned and the port where each host sits.",
  steps=["`make solve P=03`, ping host1-host3.", "`bridge fdb show br br_default` on leaf1: find host1's MAC on swp8."],
  base="p03-vlans-trunking", wait=12,
  checks=[("local", "docker exec %shost1 ping -c2 -W2 172.16.2.3 >/dev/null; M=$(docker exec %shost1 cat /sys/class/net/eth2/address); docker exec %sleaf1 bridge fdb show br br_default | grep -i $M" % (B, B, B), r"dev swp8 vlan 2", "host1's MAC is learned on swp8 VLAN 2")],
  qa=[("How long does a MAC entry last?", "The aging time (300 seconds by default) when no traffic is seen from that MAC.")])

U(id=31, level=2, area="Routing", src="Day 4 U9/U10", kind="RUN", lab="bootcamp", mins=10,
  title="/31 point-to-point link",
  goal="Use /31 to save addresses on routed links.",
  steps=["leaf1 swp1 10.9.9.0/31 and spine3 swp1 10.9.9.1/31.", "Ping between both ends of the link."],
  setup={"leaf1": ["nv set interface swp1 ip address 10.9.9.0/31"], "spine3": ["nv set interface swp1 ip address 10.9.9.1/31"]},
  checks=[("leaf1", "ping -c 2 -W 2 10.9.9.1", r" 0% packet loss", "ping over the /31 link")],
  qa=[("Why is /31 valid for a point-to-point link?", "RFC 3021: no network/broadcast address is needed on a two-point link, so 2 addresses are enough.")])

U(id=32, level=2, area="BGP", src="Day 4 U13 (BGP Unnumbered)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP unnumbered: the first session",
  goal="Form an eBGP session between leaf1 and spine3 without IP addresses on the link.",
  steps=["leaf1 ASN 65101, spine3 ASN 65100, neighbor swp1 remote-as external.", "`vtysh -c 'show bgp summary'`: the peer is Established."],
  setup={"leaf1": ["nv set interface swp1", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1", "nv set vrf default router bgp neighbor swp1 remote-as external"],
         "spine3": ["nv set interface swp1", "nv set router bgp autonomous-system 65100", "nv set router bgp router-id 172.16.100.3", "nv set vrf default router bgp neighbor swp1 remote-as external"]},
  checks=[("leaf1", "vtysh -c 'show bgp summary json'", r'"state":\s*"Established"', "session Established")],
  qa=[("Where does the next hop address come from?", "The neighbor's IPv6 link-local address learned through neighbor discovery (RFC 5549).")])

U(id=33, level=2, area="BGP", src="Day 4 U13", kind="RUN", lab="bootcamp", mins=15,
  title="BGP: advertising loopbacks and prefixes",
  goal="Exchange loopback prefixes between the switches through BGP.",
  steps=["`make solve P=05`.", "`vtysh -c 'show ip route bgp'` on leaf1: leaf2's loopback and the spines'."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route bgp'", r"172\.16\.100\.2/32", "leaf1 knows leaf2's loopback"), ("leaf1", "vtysh -c 'show ip route bgp'", r"172\.16\.28\.0/24", "leaf1 knows leaf2's host subnet")],
  qa=[("What does the network command do under the address-family?", "It tells BGP to advertise that prefix if it exists in the routing table.")])

U(id=34, level=2, area="BGP", src="Day 4 U12 (BGP in the Data Center)", kind="RUN", lab="bootcamp", mins=15,
  title="ASN plan and router-id",
  goal="Verify the ASN plan: spines share an ASN, every leaf has its own.",
  steps=["`make solve P=05`.", "`show bgp summary` on leaf1 (AS 65101) and spine3 (AS 65100)."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show bgp summary'", r"local AS number 65101", "leaf1 AS 65101"), ("spine3", "vtysh -c 'show bgp summary'", r"local AS number 65100", "spine3 AS 65100"),
          ("leaf1", "vtysh -c 'show bgp summary'", r"router identifier 172\.16\.100\.1", "router-id = loopback")],
  qa=[("Why must leaf ASNs be unique in an eBGP-everywhere design?", "So AS-path loop prevention does not drop routes between leaves and the peering stays external.")])

U(id=35, level=2, area="BGP", src="Day 4 U12", kind="RUN", lab="bootcamp", mins=15,
  title="ECMP: two equal-cost paths",
  goal="See the route to a remote subnet use both spines.",
  steps=["`make solve P=05`.", "`show ip route 172.16.28.0/24`: two link-local next hops."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("leaf1", "vtysh -c 'show ip route 172.16.28.0/24'", r"swp1.*swp2|swp2.*swp1", "two next hops through swp1 and swp2")],
  qa=[("What makes ECMP work between different ASNs?", "maximum-paths and multipath-relax in BGP; nv-lite renders them automatically.")])

U(id=36, level=2, area="InfiniBand", src="Day 2 hands-on P2", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: link status with iblinkinfo",
  goal="Read the physical and logical status of every fabric link.",
  steps=["`iblinkinfo | head -20`.", "Count the Active links."],
  checks=[("ib:", "iblinkinfo | grep -c Active", r"^\d{2,}$", "dozens of Active links"), ("ib:", "iblinkinfo | head -4", r"LinkUp", "physical state LinkUp")],
  qa=[("What does Active/LinkUp mean?", "Logical state Active (the SM has configured the port) and physical state LinkUp (normal signal).")])

U(id=37, level=2, area="InfiniBand", src="Day 2 U2 and hands-on P4", kind="RUN", lab="ib", mins=10,
  title="InfiniBand: the master subnet manager",
  goal="Identify the master SM, its LID and its state.",
  steps=["`sminfo`.", "Match the SM LID with the ibstat result."],
  checks=[("ib:", "sminfo", r"SMINFO_MASTER", "the SM is MASTER"), ("ib:", "sminfo", r"sm lid 1\b", "the SM is at LID 1")],
  qa=[("How many master SMs per subnet?", "Only one; other SMs are standby and take over if the master fails.")])

U(id=38, level=2, area="InfiniBand", src="Day 2 U2 (LFT) and hands-on P4", kind="RUN", lab="ib", mins=15,
  title="InfiniBand: the Linear Forwarding Table",
  goal="Read a switch forwarding table: destination LID to exit port.",
  steps=["`ibroute 2` (leaf01).", "Count the destinations per exit port."],
  checks=[("ib:", "ibroute 2 | grep -c '^0x'", r"^2\d$", "the LFT holds about 24 destinations"), ("ib:", "ibroute 2", r"dgx01 mlx5_0", "HCA destinations are listed")],
  qa=[("Who computes and programs the LFT?", "The Subnet Manager through its routing engine (e.g. ftree, updn).")])

U(id=39, level=2, area="InfiniBand", src="Day 2 hands-on P5", kind="RUN", lab="ib", mins=15,
  title="InfiniBand: ibtracert, rail-local vs cross-rail",
  goal="Trace the path between LIDs and tell a one-leaf path from a path through a spine.",
  steps=["`ibtracert 5 12` (same leaf).", "`ibtracert 5 8` (different rail, through a spine)."],
  checks=[("ib:", "ibtracert 5 12", r"!spine", "the one-leaf path has no spine"), ("ib:", "ibtracert 5 8", r"spine", "the cross-rail path goes through a spine")],
  qa=[("Why does NCCL like rail-aligned traffic?", "Fewer hops, low latency and no load on the spines.")])

U(id=40, level=2, area="InfiniBand", src="Day 2 hands-on P2", kind="RUN", lab="ib", fresh=True, mins=10,
  title="InfiniBand: port counters with perfquery",
  goal="Read the error and traffic counters of a port.",
  steps=["`perfquery 2 1`.", "Look at SymbolErrorCounter, LinkDownedCounter, PortXmitDiscards."],
  checks=[("ib:", "perfquery 2 1", r"PortXmitData", "traffic counters are available"), ("ib:", "perfquery 2 1", r"SymbolErrorCounter:\.+0\b", "no symbol errors in the healthy state")],
  qa=[("Which counters point to a bad cable?", "SymbolErrorCounter, LinkErrorRecoveryCounter and LinkDownedCounter that keep rising.")])

U(id=41, level=2, area="MIG", src="Day 1 U4 (MIG profile)", kind="CALC", mins=10,
  title="MIG: valid profile combinations",
  goal="Compute the remaining slices after creating 3 instances of 2g.10gb on a 7-slice GPU.",
  steps=["The GPU is divided into 7 compute slices; a 2g profile uses 2 slices.", "3 x 2g = 6 slices, 1 slice left for one 1g.5gb."],
  calc="7-3*2", expect=1, solution="7 - 3x2 = 1 slice left -> add 1x 1g.5gb (profiles as listed by `nvidia-smi mig -lgip`)",
  qa=[("Which command lists the available profiles?", "`sudo nvidia-smi mig -lgip`.")])

U(id=42, level=2, area="GPU tools", src="Day 1 outline (DCGM), Day 1 U4", kind="DRILL", mins=20,
  title="Drill: nvidia-smi and DCGM",
  goal="Memorize the basic GPU diagnostic commands and what they mean (not executed: there is no GPU).",
  steps=["Write the command for each question, then compare with the key."],
  drill=[("nvidia-smi", "Summary of GPUs, driver, memory, processes; plus the MIG devices section when MIG is enabled."), ("nvidia-smi -L", "List of GPUs and UUIDs (and MIG devices)."),
         ("nvidia-smi topo -m", "Topology matrix: NVLink (NV#), PIX/PXB/PHB/SYS to NICs and CPU affinity."), ("dcgmi discovery -l", "The GPUs known to DCGM."),
         ("dcgmi diag -r 1", "Level 1 diagnostic (quick); levels 2/3 are deeper and longer.")],
  qa=[("When do you use dcgmi diag instead of nvidia-smi?", "nvidia-smi for a quick status; dcgmi diag to validate health (stress, memory, PCIe) before handing GPUs to a tenant.")])

U(id=43, level=2, area="BCM", src="Day 5 U2 and hands-on P1", kind="DRILL", mins=20,
  title="Drill: cmsh basics (device and category)",
  goal="Practice the cmsh flow: view, add, clone a node, commit (not executed: there is no BCM).",
  steps=["Write the command sequence, then compare with the key."],
  drill=[("cmsh\n[bcm]% device\n[bcm->device]% list", "Enter the management shell, device mode, list the nodes."),
         ("[bcm->device]% add physicalnode node002 10.141.0.2\n[bcm->device*[node002*]% commit", "Add a physical node; the change only takes effect after commit."),
         ("[bcm->device]% clone node001 node002", "Duplicate a node's configuration."), ("[bcm]% category\n[bcm->category]% list", "Category mode: groups of nodes sharing configuration.")],
  qa=[("What does the * in the cmsh prompt mean?", "There are changes that are not committed yet.")])

U(id=44, level=2, area="Container", src="Day 1 outline (NGC, Docker)", kind="DRILL", mins=15,
  title="Drill: GPU containers and NGC",
  goal="Know the flow of running a GPU container from the NGC registry (not executed: there is no GPU).",
  steps=["Write the command that runs a container with access to all GPUs and checks the GPUs inside it."],
  drill=[("docker run --rm --gpus all nvcr.io/nvidia/pytorch:<tag> nvidia-smi", "Runs nvidia-smi inside an NGC container with all GPUs (needs the NVIDIA Container Toolkit)."),
         ("docker images", "Images already in the local cache; a cache shortens image pull time on a node.")],
  qa=[("Why use NGC images?", "Tested and optimized by NVIDIA (CUDA, cuDNN, NCCL) so results are consistent across nodes.")])

U(id=45, level=2, area="Performance", src="Day 5 Basic Performance Training", kind="CALC", mins=15,
  title="Theoretical InfiniBand throughput with the bandwidth factor",
  goal="Compute the maximum bandwidth of a 400G port from the header overhead.",
  steps=["IB: overhead LRH8 + BTH12 + RETH16 + ICRC4 + VCRC2 = 42 B; MTU 4092.", "Bandwidth = 400 x MTU / (MTU + overhead)."],
  calc="400*4092/(4092+42)", expect=395.94, tol=0.1,
  solution="""IB: 400 x 4092/4134 = 395.9 Gbps (material: 396)
IPoIB: 400 x 2044/(2044+66) = 387.5
RoCE: 400 x 1024/(1024+82) = 370.3
TCP: 400 x 1460/(1460+82) = 378.7""",
  qa=[("Why is RoCE lower than IB at a different MTU?", "Larger header overhead (82 B vs 42 B) and an MTU of 1024 lowers the payload ratio.")])
