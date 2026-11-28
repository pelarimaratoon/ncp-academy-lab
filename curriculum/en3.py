"""English overlay, level 3 (046-070)."""
from curriculum.api import E

E(46, title="BGP peer-group",
  goal="Group identical neighbor configuration into one peer-group (scales to many spines).",
  steps=["On leaf1 create `peer-group SPINE remote-as external`.", "Attach swp1 and swp2 to the group: `neighbor swp1 peer-group SPINE`.", "Check the sessions and `show running-config | include peer-group`."],
  checks=["two sessions Established through the peer-group", "the configuration uses the peer-group"],
  qa=[("What is the benefit of a peer-group?", "One place to change policy/timers for all similar neighbors; fewer configuration mistakes and less update load.")])

E(47, title="BGP timers: keepalive and hold",
  goal="Shorten the timers so failures are detected faster.",
  steps=["Set `timers keepalive 1 hold 3` on the neighbor on leaf1 and spine3.", "`show bgp neighbors swp1` shows a 3-second hold time."],
  checks=["hold timer of 3 seconds is installed"],
  qa=[("What is the risk of timers that are too short?", "Excessive flapping when the CPU is busy; prefer BFD for fast detection and keep BGP timers moderate.")])

E(48, title="BFD: fast link failure detection",
  goal="Enable BFD on the BGP session and see the BFD session come up.",
  steps=["`nv set vrf default router bgp neighbor swp1 bfd enable on` on both sides.", "`vtysh -c 'show bfd peers brief'`: status up."],
  checks=["BFD session is up"],
  qa=[("Why is BFD used together with BGP in an AI fabric?", "The 9-second BGP hold time is too long for training; BFD detects a failure in hundreds of milliseconds and triggers route withdrawal.")])

E(49, title="Redistribute connected",
  goal="Advertise every connected subnet without writing each network by hand.",
  steps=["leaf1 swp8 10.8.8.1/24.", "`nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on`.", "On spine3: the prefix 10.8.8.0/24 learned through BGP."],
  checks=["spine3 learns 10.8.8.0/24"],
  qa=[("What is the risk of redistribute connected?", "Every connected interface (including management) leaks into the fabric; in production use a route-map/filter.")])

E(50, title="BGP numbered neighbor with an IP address",
  goal="Form a classic eBGP session with /30 addresses and compare it with unnumbered.",
  steps=["leaf1 swp1 10.1.3.1/30, spine3 swp1 10.1.3.2/30.", "`neighbor 10.1.3.2 remote-as 65100` (leaf1) and `neighbor 10.1.3.1 remote-as 65101` (spine3)."],
  checks=["peer 10.1.3.2 AS 65100", "session Established"],
  qa=[("What is the advantage of unnumbered over numbered?", "No link addresses to plan, exhaust or mistype; suits large fabrics.")])

E(51, title="Why don't spines see each other's loopbacks?",
  goal="Understand AS-path loop prevention in a design where the spines share an ASN.",
  steps=["`make solve P=05`.", "On spine3: `show ip route 172.16.100.4/32` (not present).", "From leaf1 both spine loopbacks are visible."],
  checks=["spine3 has no route to spine4's loopback", "leaf1 has a route to spine4"],
  qa=[("How can the spines see each other?", "Different ASNs per spine or `allowas-in`; usually unnecessary because the spines only transit.")])

E(52, title="Prefix aggregation",
  goal="Summarize leaf2's two host /24s into one /23 to shrink the spine routing table.",
  steps=["`make solve P=05`.", "On leaf2: `nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23`.", "172.16.28.0/23 appears on spine3."],
  checks=["spine3 receives the /23 aggregate"],
  qa=[("What is the trade-off of aggregation?", "A smaller routing table, but the failure of specific prefixes is hidden (blackhole when a member dies).")])

E(53, title="Static VXLAN with head-end replication",
  goal="Bridge L2 between the leaves with VXLAN and no EVPN: the VTEP list is written by hand and MACs are learned in the data plane.",
  steps=["Start from the P05 underlay (loopbacks reach each other).", "Remove L3 on swp8; swp8 access VLAN 10; VLAN 10 -> VNI 10.",
         "`nve vxlan source address <loopback>`, `nve vxlan mac-learning on`, `flooding head-end-replication <peer loopback>`.", "host1 and host3 in one subnet 10.10.10.0/24: ping."],
  checks=["ping across static VXLAN", "flood entry to leaf2's VTEP"],
  qa=[("What is the weakness of static VXLAN?", "A manual VTEP list (does not scale) and flood-and-learn; EVPN replaces it with a BGP control plane.")])

E(54, title="EVPN L2 VNI end to end",
  goal="Build an L2 overlay with EVPN and inspect the VNIs and remote VTEPs.",
  steps=["`make solve P=06`.", "`show evpn vni` on leaf1: VNI 10 and 20 with one remote VTEP.", "Ping host1-host3."],
  checks=["VNI 10 L2 exists", "VNI 20 L2 exists", "host1 to host3 over VNI 10"],
  qa=[("What is the difference from static VXLAN?", "VTEPs and MACs are advertised through BGP EVPN (Type-3/Type-2); there is no manual list and flooding is limited.")])

E(55, title="Different VLANs per leaf, same VNI",
  goal="Show that VLANs are local and the VNI is global.",
  steps=["`make solve P=06`.", "leaf1: VNI 10 = VLAN 10; leaf2: VNI 10 = VLAN 100.", "Compare `bridge vlan show dev vxlan10` on both leaves (the PVID VLAN on the VXLAN port)."],
  checks=["leaf1: vxlan10 (VNI 10) maps VLAN 10", "leaf2: vxlan10 (VNI 10) maps VLAN 100"],
  qa=[("Why is this useful in operations?", "Every rack/leaf can use its own VLAN IDs without clashes; only the VNI has to be consistent.")])

E(56, title="EVPN route types: Type-2 and Type-3",
  goal="Recognize MAC/IP routes (Type-2) and inclusive multicast routes (Type-3).",
  steps=["`make solve P=06`, ping between hosts.", "`show bgp l2vpn evpn route type macip` (Type-2).", "`... type multicast` (Type-3)."],
  checks=["Type-2 route (MAC/IP)", "Type-3 route (flood list)"],
  qa=[("What does Type-3 do?", "It announces the VTEPs taking part in a VNI so BUM flooding is only sent to the relevant VTEPs (head-end replication).")])

E(57, title="Two tenants with the same subnet (overlapping IPs)",
  goal="Separate two tenants with different VNIs even though both use 192.168.1.0/24.",
  steps=["`make uc UC=2 A=up` (or run the verification below).", "host1/host3 = tenant A (VNI 5100), host2/host4 = tenant B (VNI 5200).", "host1 cannot reach host4 although they share a subnet."],
  checks=["tenant A reaches itself", "tenant B reaches itself", "isolation between tenants"],
  qa=[("Why does ARP not leak between tenants?", "Broadcast is limited to the VNI domain; a different VNI means a different L2 domain.")])

E(58, title="MTU and jumbo frames across VXLAN",
  goal="Prove that a 9000-byte jumbo ping passes through the overlay (50 bytes of overhead).",
  steps=["`make solve P=06`; set the host MTU to 9000.", "`ping -M do -s 8972 172.16.10.28` from host1."],
  checks=["a 9000-byte packet passes through VXLAN", "vxlan10 MTU = 9166 (9216 - 50)"],
  qa=[("Where does 9166 come from?", "The 9216 underlay MTU minus the 50 bytes of VXLAN overhead (outer IP 20 + UDP 8 + VXLAN 8 + inner Ethernet 14).")])

E(59, title="Observing BUM flooding in VXLAN",
  goal="Capture UDP 4789 traffic and understand the encapsulation.",
  steps=["`make solve P=06`.", "On leaf1: `tcpdump -ni any udp port 4789` while pinging host1-host3.", "Look at the VXLAN packets with VNI 10."],
  checks=["VXLAN packets are visible in the underlay"],
  qa=[("Which UDP port does VXLAN use?", "4789 (IANA).")])

E(60, title="Rail fabric: BGP and BFD ready",
  goal="Make sure the rail-optimized underlay (4 rail leaves, 2 spines) is fully up.",
  steps=["`make uc UC=1 A=up` and wait about 20 seconds.", "Every leaf: 2 peers; spines: 4 peers; BFD up."],
  checks=["leaf1: 2 uplinks Established", "spine1: 4 peers Established", "BFD up"],
  qa=[("Why 4 rail leaves and not 2?", "One leaf per rail: NIC N of every server always goes to leaf N, so rail-aligned traffic stays local to one leaf.")])

E(61, title="Rail-local vs cross-rail: hop count",
  goal="Prove that the rail-local path is 1 leaf hop and the cross-rail path is 3 hops (leaf-spine-leaf).",
  steps=["`traceroute -n -s 10.1.1.1 10.1.2.1` from gpu1.", "`traceroute -n -s 10.1.1.1 10.2.2.1`."],
  checks=["rail-local: the destination is at hop 2 (only leaf1 in between)", "cross-rail: the destination is at hop 4 (leaf, spine, leaf)"],
  qa=[("What is the impact on NCCL?", "Rail-aligned traffic takes the shortest path; cross-rail traffic loads the spines and adds latency.")])

E(62, title="Policy routing on a multi-NIC GPU server",
  goal="Understand why a server with 4 NICs needs an `ip rule` per source address.",
  steps=["`ip rule` and `ip route show table 101` on gpu1.", "Without the rules, replies can leave through the wrong NIC."],
  checks=["a rule per NIC1 source", "table 101 default via leaf1"],
  qa=[("Why does a single default route fail on a multi-NIC host?", "Replies use the main table so they can leave through another NIC (asymmetric) and get dropped by rp_filter or end up on the wrong rail.")])

E(63, title="ECMP polarization with elephant flows",
  goal="Measure the distribution of 16 flows between two servers with L3 vs L4 hashing.",
  steps=["`make solve P=05`.", "`python3 validation/usecases.py uc3-ecmp`.", "L3 hash: one uplink carries almost 100%; L4 hash: the flows spread."],
  checks=["the L3 hash polarizes", "the L4 hash distributes"],
  qa=[("How do vendors fight polarization?", "Flowlet/dynamic load balancing, adaptive routing or packet spraying in silicon.")])

E(64, title="InfiniBand: link failure and SM rerouting",
  goal="Cut the leaf01-spine01 uplink and watch the SM reprogram the LFT.",
  steps=["`make uc UC=4 A=break`.", "Every remote destination now exits through port 22.", "`make uc UC=4 A=restore`."],
  checks=["the new path goes through spine02", "port 22 carries the destinations that were split before"],
  qa=[("Why is a re-sweep needed?", "The SM recomputes routing after a topology change (triggered by SIGHUP in this lab).")])

E(65, title="InfiniBand: the updn routing engine",
  goal="Run OpenSM with the Up/Down routing engine and make sure the LFT is programmed.",
  steps=["Restart the simulator: `docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`.", "Check the OpenSM log and `ibroute 2`."],
  checks=["OpenSM runs with the updn routing engine", "SM master", "LFT programmed"],
  qa=[("When to choose ftree vs updn?", "ftree for a regular fat tree (better performance); updn is general-purpose for irregular topologies and deadlock-free.")])

E(66, title="InfiniBand: finding a problem port from counters",
  goal="Inject errors on one port and detect them with perfquery.",
  steps=["`docker exec ncp-ibsim ibsim-cmd PerformanceSet '\"leaf01\"[1]' PortCounters.SymbolErrorCounter=900`.", "`perfquery 2 1`: SymbolErrorCounter 900."],
  checks=["the error counter is visible", "other ports are clean"],
  qa=[("What is the field action?", "Clear the counters (`ibdiagnet -pc`), wait and see whether they rise again; reseat/replace the cable or transceiver and repeat.")])

E(67, title="InfiniBand: comparing topology snapshots",
  goal="Mimic topology compare: snapshot before and after a link failure, then diff.",
  steps=["`ibnetdiscover > a.topo`.", "Cut a link (ibsim Unlink), re-sweep the SM.", "`ibnetdiscover > b.topo`, then `diff a.topo b.topo`."],
  checks=["the topology diff shows the change"],
  qa=[("Which UFM feature is equivalent?", "Topology Compare: a master topology is stored as the reference and compared daily or on demand.")])

E(68, title="Drill: the ibdiagnet fabric debug flow",
  goal="Memorize the debug process and how to read the ibdiagnet summary (a proprietary tool, not in the simulator).",
  steps=["Write the 5-step debug order, then compare with the key."],
  drill=["Step 1: clear all counters and start the test.", "Step 2: give errors time to appear.", "Step 3: check errors above the threshold; verify link speed/width.", "Step 4: fix the problem links.", "Step 5: repeat until the fabric is clean."],
  qa=[("What is in the default output?", "ibdiagnet.log, .lst (nodes/ports/links), .fdbs (forwarding tables), .sm, .pm (counters), .pkey, .db_csv."), ("What do the severities mean?", "I = informational, W = warning, E = error.")])

E(69, title="Two-tier fat tree capacity",
  goal="Compute the maximum endpoint count of a non-blocking two-tier fat tree built from 64-port switches.",
  steps=["Leaf: 32 ports down, 32 up.", "Spine: 64 ports; the maximum number of leaves = 64.", "Endpoints = leaves x 32."],
  solution="64 leaves x 32 downlinks = 2048 endpoints (equal to one 2K rail POD per rail)",
  qa=[("How do you scale beyond that?", "Add a core tier (three tiers) or use many PODs as in the 8 POD x 2K rail design.")])

E(70, title="Writing and validating a mig-parted configuration",
  goal="Write a MIG Partition Editor config.yaml and check its skeleton automatically.",
  steps=["Create a config with the labels `all-disabled` and `all-1g.5gb`.", "Validate: `mig-configs` -> label -> devices, mig-enabled, mig-devices."],
  checks=["the mig-parted YAML skeleton is valid"],
  qa=[("Which command applies it?", "`sudo nvidia-mig-parted apply -f config.yaml -c all-1g.5gb`; MIG Manager makes it persistent across reboots.")])
