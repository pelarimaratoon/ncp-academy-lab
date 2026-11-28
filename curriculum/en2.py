"""English overlay, level 2 (021-045)."""
from curriculum.api import E

E(21, title="VLAN access port and isolation",
  goal="Separate two hosts on one switch with different VLANs, then join them by changing the port VLAN.",
  steps=["On leaf1: `nv set bridge domain br_default vlan 10,20`; swp8 access 10, swp9 access 20; apply.", "host1 192.168.5.1/24 and host2 192.168.5.2/24: ping fails (different VLANs).", "Move swp9 to VLAN 10, apply, wait for STP (~8 seconds): ping works."],
  checks=["different VLANs: host1 cannot reach host2", "move swp9 to VLAN 10", "same VLAN: host1 reaches host2"],
  qa=[("What does access port mean?", "A port that carries one VLAN untagged (PVID/untagged) to a host.")])

E(22, title="Trunk between switches and the native VLAN",
  goal="Carry two VLANs over a single trunk link between the leaves.",
  steps=["leaf1 and leaf2: VLAN 10,20; swp8 access 10, swp9 access 20; swp5 `bridge domain br_default` (trunk).", "host1 and host3 in VLAN 10 (192.168.10.x); host2 and host4 in VLAN 20 (192.168.20.x).", "`bridge vlan show dev swp5`: VLAN 10 and 20 tagged, VLAN 1 untagged."],
  checks=["swp5 carries VLAN 10 and 20", "VLAN 10 crosses the trunk", "VLAN 20 crosses the trunk"],
  qa=[("What is the native VLAN?", "The VLAN carried untagged on a trunk (VLAN 1 by default on Cumulus).")])

E(23, title="STP: choosing the root bridge",
  goal="Make spine3 the root bridge with a low priority.",
  steps=["`make solve P=03` (spine3 priority 4096).", "On spine3: compare `root_id` and `bridge_id` in `/sys/class/net/br_default/bridge/`."],
  checks=["spine3 is the root bridge"],
  qa=[("How is the root chosen?", "The lowest Bridge ID wins (priority, then MAC); priority is set in multiples of 4096.")])

E(24, title="STP: blocked ports break the loop",
  goal="Prove that a ring L2 topology is safe because some port is blocked.",
  steps=["`make solve P=03`.", "Count `state blocking` ports on all switches: `bridge link show`.", "Ping host1 to host3 still works."],
  checks=["at least one port is blocking", "traffic still flows without a broadcast storm"],
  qa=[("What is the risk of an L2 loop without STP?", "A broadcast storm: frames circle forever without a TTL and saturate CPU/links within seconds.")])

E(25, title="LACP bond between the leaves",
  goal="Combine two links into one 802.3ad bond and verify LACP negotiation.",
  steps=["`make solve P=04b`.", "`cat /proc/net/bonding/bond56`: both slaves up, Partner Mac Address filled in."],
  checks=["two slaves swp5 and swp6", "LACP learned the partner MAC", "traffic crosses the bond"],
  qa=[("Why is LACP safer than static mode?", "The negotiation detects miswiring and partners that do not support it before any traffic is sent.")])

E(26, title="Bond member failover",
  goal="Shut one bond link and make sure traffic is not interrupted.",
  steps=["`make solve P=04b`.", "Shut swp5 on leaf1: `ip link set swp5 down`.", "Ping host1-host3 still works over swp6."],
  checks=["ping still passes with one link"],
  qa=[("What is the bond bandwidth after one member dies?", "Half, but the connection survives; the layer3+4 hash moves flows to the remaining member.")])

E(27, title="Misconfiguration: LACP on one side, static on the other",
  goal="See the symptom of a bond mode mismatch: the LACP partner is never filled in.",
  steps=["`make solve P=04b`.", "On leaf2: `nv set interface bond56 bond mode static; nv config apply`.", "On leaf1: Partner Mac Address becomes 00:00:00:00:00:00."],
  checks=["leaf1 does not get an LACP partner"],
  qa=[("How do you diagnose it in the field?", "Check Partner Mac and Aggregator ID in /proc/net/bonding; LACP active on one side with no reply means the peer does not speak LACP.")])

E(28, title="SVI and inter-VLAN routing",
  goal="Create a gateway on the switch (SVI) so two VLANs can talk to each other.",
  steps=["leaf1: VLAN 2 (swp8) and VLAN 3 (swp9).", "`nv set interface vlan2 ip address 172.16.2.1/24` and vlan3 172.16.3.1/24.", "host1 172.16.2.11 gateway .1; host2 172.16.3.12 gateway .1; ping across VLANs."],
  checks=["inter-VLAN routing through the SVI", "SVI vlan2 holds the gateway"],
  qa=[("What is the difference between an SVI and a routed port?", "An SVI is the L3 interface of a VLAN on a bridge; a routed port is L3 directly on a physical port.")])

E(29, title="VRR: virtual gateway with a shared MAC",
  goal="Make sure the host receives the same virtual MAC for the anycast gateway.",
  steps=["`make solve P=04`.", "From host1: `ping 172.16.2.254`, then `ip neigh show 172.16.2.254`.", "The MAC must be 00:00:5e:00:01:02."],
  checks=["gateway MAC = VRR MAC"],
  qa=[("Why does the VRR gateway survive when one leaf dies?", "Both leaves hold the same virtual IP and MAC; the host sees no difference as long as it is attached to a live leaf.")])

E(30, title="Bridge MAC table",
  goal="Read the MAC addresses the bridge has learned and the port where each host sits.",
  steps=["`make solve P=03`, ping host1-host3.", "`bridge fdb show br br_default` on leaf1: find host1's MAC on swp8."],
  checks=["host1's MAC is learned on swp8 VLAN 2"],
  qa=[("How long does a MAC entry last?", "The aging time (300 seconds by default) when no traffic is seen from that MAC.")])

E(31, title="/31 point-to-point link",
  goal="Use /31 to save addresses on routed links.",
  steps=["leaf1 swp1 10.9.9.0/31 and spine3 swp1 10.9.9.1/31.", "Ping between both ends of the link."],
  checks=["ping over the /31 link"],
  qa=[("Why is /31 valid for a point-to-point link?", "RFC 3021: no network/broadcast address is needed on a two-point link, so 2 addresses are enough.")])

E(32, title="BGP unnumbered: the first session",
  goal="Form an eBGP session between leaf1 and spine3 without IP addresses on the link.",
  steps=["leaf1 ASN 65101, spine3 ASN 65100, neighbor swp1 remote-as external.", "`vtysh -c 'show bgp summary'`: the peer is Established."],
  checks=["session Established"],
  qa=[("Where does the next hop address come from?", "The neighbor's IPv6 link-local address learned through neighbor discovery (RFC 5549).")])

E(33, title="BGP: advertising loopbacks and prefixes",
  goal="Exchange loopback prefixes between the switches through BGP.",
  steps=["`make solve P=05`.", "`vtysh -c 'show ip route bgp'` on leaf1: leaf2's loopback and the spines'."],
  checks=["leaf1 knows leaf2's loopback", "leaf1 knows leaf2's host subnet"],
  qa=[("What does the network command do under the address-family?", "It tells BGP to advertise that prefix if it exists in the routing table.")])

E(34, title="ASN plan and router-id",
  goal="Verify the ASN plan: spines share an ASN, every leaf has its own.",
  steps=["`make solve P=05`.", "`show bgp summary` on leaf1 (AS 65101) and spine3 (AS 65100)."],
  checks=["leaf1 AS 65101", "spine3 AS 65100", "router-id = loopback"],
  qa=[("Why must leaf ASNs be unique in an eBGP-everywhere design?", "So AS-path loop prevention does not drop routes between leaves and the peering stays external.")])

E(35, title="ECMP: two equal-cost paths",
  goal="See the route to a remote subnet use both spines.",
  steps=["`make solve P=05`.", "`show ip route 172.16.28.0/24`: two link-local next hops."],
  checks=["two next hops through swp1 and swp2"],
  qa=[("What makes ECMP work between different ASNs?", "maximum-paths and multipath-relax in BGP; nv-lite renders them automatically.")])

E(36, title="InfiniBand: link status with iblinkinfo",
  goal="Read the physical and logical status of every fabric link.",
  steps=["`iblinkinfo | head -20`.", "Count the Active links."],
  checks=["dozens of Active links", "physical state LinkUp"],
  qa=[("What does Active/LinkUp mean?", "Logical state Active (the SM has configured the port) and physical state LinkUp (normal signal).")])

E(37, title="InfiniBand: the master subnet manager",
  goal="Identify the master SM, its LID and its state.",
  steps=["`sminfo`.", "Match the SM LID with the ibstat result."],
  checks=["the SM is MASTER", "the SM is at LID 1"],
  qa=[("How many master SMs per subnet?", "Only one; other SMs are standby and take over if the master fails.")])

E(38, title="InfiniBand: the Linear Forwarding Table",
  goal="Read a switch forwarding table: destination LID to exit port.",
  steps=["`ibroute 2` (leaf01).", "Count the destinations per exit port."],
  checks=["the LFT holds about 24 destinations", "HCA destinations are listed"],
  qa=[("Who computes and programs the LFT?", "The Subnet Manager through its routing engine (e.g. ftree, updn).")])

E(39, title="InfiniBand: ibtracert, rail-local vs cross-rail",
  goal="Trace the path between LIDs and tell a one-leaf path from a path through a spine.",
  steps=["`ibtracert 5 12` (same leaf).", "`ibtracert 5 8` (different rail, through a spine)."],
  checks=["the one-leaf path has no spine", "the cross-rail path goes through a spine"],
  qa=[("Why does NCCL like rail-aligned traffic?", "Fewer hops, low latency and no load on the spines.")])

E(40, title="InfiniBand: port counters with perfquery",
  goal="Read the error and traffic counters of a port.",
  steps=["`perfquery 2 1`.", "Look at SymbolErrorCounter, LinkDownedCounter, PortXmitDiscards."],
  checks=["traffic counters are available", "no symbol errors in the healthy state"],
  qa=[("Which counters point to a bad cable?", "SymbolErrorCounter, LinkErrorRecoveryCounter and LinkDownedCounter that keep rising.")])

E(41, title="MIG: valid profile combinations",
  goal="Compute the remaining slices after creating 3 instances of 2g.10gb on a 7-slice GPU.",
  steps=["The GPU is divided into 7 compute slices; a 2g profile uses 2 slices.", "3 x 2g = 6 slices, 1 slice left for one 1g.5gb."],
  solution="7 - 3x2 = 1 slice left -> add 1x 1g.5gb (profiles as listed by `nvidia-smi mig -lgip`)",
  qa=[("Which command lists the available profiles?", "`sudo nvidia-smi mig -lgip`.")])

E(42, title="Drill: nvidia-smi and DCGM",
  goal="Memorize the basic GPU diagnostic commands and what they mean (not executed: there is no GPU).",
  steps=["Write the command for each question, then compare with the key."],
  drill=["Summary of GPUs, driver, memory, processes; plus the MIG devices section when MIG is enabled.", "List of GPUs and UUIDs (and MIG devices).",
         "Topology matrix: NVLink (NV#), PIX/PXB/PHB/SYS to NICs and CPU affinity.", "The GPUs known to DCGM.", "Level 1 diagnostic (quick); levels 2/3 are deeper and longer."],
  qa=[("When do you use dcgmi diag instead of nvidia-smi?", "nvidia-smi for a quick status; dcgmi diag to validate health (stress, memory, PCIe) before handing GPUs to a tenant.")])

E(43, title="Drill: cmsh basics (device and category)",
  goal="Practice the cmsh flow: view, add, clone a node, commit (not executed: there is no BCM).",
  steps=["Write the command sequence, then compare with the key."],
  drill=["Enter the management shell, device mode, list the nodes.", "Add a physical node; the change only takes effect after commit.", "Duplicate a node's configuration.", "Category mode: groups of nodes sharing configuration."],
  qa=[("What does the * in the cmsh prompt mean?", "There are changes that are not committed yet.")])

E(44, title="Drill: GPU containers and NGC",
  goal="Know the flow of running a GPU container from the NGC registry (not executed: there is no GPU).",
  steps=["Write the command that runs a container with access to all GPUs and checks the GPUs inside it."],
  drill=["Runs nvidia-smi inside an NGC container with all GPUs (needs the NVIDIA Container Toolkit).", "Images already in the local cache; a cache shortens image pull time on a node."],
  qa=[("Why use NGC images?", "Tested and optimized by NVIDIA (CUDA, cuDNN, NCCL) so results are consistent across nodes.")])

E(45, title="Theoretical InfiniBand throughput with the bandwidth factor",
  goal="Compute the maximum bandwidth of a 400G port from the header overhead.",
  steps=["IB: overhead LRH8 + BTH12 + RETH16 + ICRC4 + VCRC2 = 42 B; MTU 4092.", "Bandwidth = 400 x MTU / (MTU + overhead)."],
  solution="IB: 400 x 4092/4134 = 395.9 Gbps (material: 396)\nIPoIB: 400 x 2044/(2044+66) = 387.5\nRoCE: 400 x 1024/(1024+82) = 370.3\nTCP: 400 x 1460/(1460+82) = 378.7",
  qa=[("Why is RoCE lower than IB at a different MTU?", "Larger header overhead (82 B vs 42 B) and an MTU of 1024 lowers the payload ratio.")])
