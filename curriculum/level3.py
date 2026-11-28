"""Level 3 - Intermediate (046-070)."""
import os

from curriculum.api import U, H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"
U1 = "clab-ncp-uc1-"
UC = "python3 %s/validation/usecases.py " % ROOT


def bgp(asn, lo, peers=("swp1", "swp2"), extra=()):
    """full underlay config for one bootcamp switch"""
    n = ["nv set interface lo ip address %s/32" % lo, "nv set interface " + ",".join(peers), "nv set router bgp autonomous-system %s" % asn, "nv set router bgp router-id %s" % lo]
    for p in peers:
        n.append("nv set vrf default router bgp neighbor %s remote-as external" % p)
    n.append("nv set vrf default router bgp address-family ipv4-unicast network %s/32" % lo)
    return n + list(extra)


U(id=46, level=3, area="BGP", src="Day 4 U12 (peer-group)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP peer-group",
  goal="Group identical neighbor configuration into one peer-group (scales to many spines).",
  steps=["On leaf1 create `peer-group SPINE remote-as external`.", "Attach swp1 and swp2 to the group: `neighbor swp1 peer-group SPINE`.", "Check the sessions and `show running-config | include peer-group`."],
  setup={"leaf1": ["nv set interface lo ip address 172.16.100.1/32", "nv set interface swp1-2", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1",
                   "nv set vrf default router bgp peer-group SPINE remote-as external", "nv set vrf default router bgp neighbor swp1 peer-group SPINE", "nv set vrf default router bgp neighbor swp2 peer-group SPINE"],
         "spine3": bgp(65100, "172.16.100.3", ("swp1",)), "spine4": bgp(65100, "172.16.100.4", ("swp1",))},
  checks=[("leaf1", "vtysh -c 'show bgp summary json' | grep -c Established", r"^2$", "two sessions Established through the peer-group"), ("leaf1", "vtysh -c 'show running-config'", r"peer-group SPINE", "the configuration uses the peer-group")],
  qa=[("What is the benefit of a peer-group?", "One place to change policy/timers for all similar neighbors; fewer configuration mistakes and less update load.")])

U(id=47, level=3, area="BGP", src="Day 4 U12 (timers)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP timers: keepalive and hold",
  goal="Shorten the timers so failures are detected faster.",
  steps=["Set `timers keepalive 1 hold 3` on the neighbor on leaf1 and spine3.", "`show bgp neighbors swp1` shows a 3-second hold time."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set vrf default router bgp neighbor swp1 timers keepalive 1", "nv set vrf default router bgp neighbor swp1 timers hold 3"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",), ["nv set vrf default router bgp neighbor swp1 timers keepalive 1", "nv set vrf default router bgp neighbor swp1 timers hold 3"])},
  checks=[("leaf1", "vtysh -c 'show bgp neighbors swp1'", r"Hold time is 3.*Keepalive interval is 1|hold time is 3", "hold timer of 3 seconds is installed")],
  qa=[("What is the risk of timers that are too short?", "Excessive flapping when the CPU is busy; prefer BFD for fast detection and keep BGP timers moderate.")])

U(id=48, level=3, area="BGP", src="Day 4 U12 (BFD)", kind="RUN", lab="bootcamp", mins=20,
  title="BFD: fast link failure detection",
  goal="Enable BFD on the BGP session and see the BFD session come up.",
  steps=["`nv set vrf default router bgp neighbor swp1 bfd enable on` on both sides.", "`vtysh -c 'show bfd peers brief'`: status up."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set vrf default router bgp neighbor swp1 bfd enable on"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",), ["nv set vrf default router bgp neighbor swp1 bfd enable on"])},
  checks=[("leaf1", "vtysh -c 'show bfd peers brief'", r"\bup\b", "BFD session is up")],
  qa=[("Why is BFD used together with BGP in an AI fabric?", "The 9-second BGP hold time is too long for training; BFD detects a failure in hundreds of milliseconds and triggers route withdrawal.")])

U(id=49, level=3, area="BGP", src="Day 4 U12 (redistribute)", kind="RUN", lab="bootcamp", mins=15,
  title="Redistribute connected",
  goal="Advertise every connected subnet without writing each network by hand.",
  steps=["leaf1 swp8 10.8.8.1/24.", "`nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on`.", "On spine3: the prefix 10.8.8.0/24 learned through BGP."],
  setup={"leaf1": bgp(65101, "172.16.100.1", ("swp1",), ["nv set interface swp8 ip address 10.8.8.1/24", "nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on"]),
         "spine3": bgp(65100, "172.16.100.3", ("swp1",))},
  checks=[("spine3", "vtysh -c 'show ip route bgp'", r"10\.8\.8\.0/24", "spine3 learns 10.8.8.0/24")],
  qa=[("What is the risk of redistribute connected?", "Every connected interface (including management) leaks into the fabric; in production use a route-map/filter.")])

U(id=50, level=3, area="BGP", src="Day 4 U11 (BGP Overview)", kind="RUN", lab="bootcamp", mins=20,
  title="BGP numbered neighbor with an IP address",
  goal="Form a classic eBGP session with /30 addresses and compare it with unnumbered.",
  steps=["leaf1 swp1 10.1.3.1/30, spine3 swp1 10.1.3.2/30.", "`neighbor 10.1.3.2 remote-as 65100` (leaf1) and `neighbor 10.1.3.1 remote-as 65101` (spine3)."],
  setup={"leaf1": ["nv set interface swp1 ip address 10.1.3.1/30", "nv set router bgp autonomous-system 65101", "nv set router bgp router-id 172.16.100.1", "nv set vrf default router bgp neighbor 10.1.3.2 remote-as 65100"],
         "spine3": ["nv set interface swp1 ip address 10.1.3.2/30", "nv set router bgp autonomous-system 65100", "nv set router bgp router-id 172.16.100.3", "nv set vrf default router bgp neighbor 10.1.3.1 remote-as 65101"]},
  checks=[("leaf1", "vtysh -c 'show bgp summary'", r"10\.1\.3\.2.*65100", "peer 10.1.3.2 AS 65100"), ("leaf1", "vtysh -c 'show bgp summary json'", r'"state":\s*"Established"', "session Established")],
  qa=[("What is the advantage of unnumbered over numbered?", "No link addresses to plan, exhaust or mistype; suits large fabrics.")])

U(id=51, level=3, area="BGP", src="Day 4 lab guide P5 (advanced question)", kind="RUN", lab="bootcamp", mins=15,
  title="Why don't spines see each other's loopbacks?",
  goal="Understand AS-path loop prevention in a design where the spines share an ASN.",
  steps=["`make solve P=05`.", "On spine3: `show ip route 172.16.100.4/32` (not present).", "From leaf1 both spine loopbacks are visible."],
  base="p05-bgp-unnumbered", wait=15,
  checks=[("spine3", "vtysh -c 'show ip route 172.16.100.4/32'", r"Network not in table", "spine3 has no route to spine4's loopback"), ("leaf1", "vtysh -c 'show ip route 172.16.100.4/32'", r"Known via", "leaf1 has a route to spine4")],
  qa=[("How can the spines see each other?", "Different ASNs per spine or `allowas-in`; usually unnecessary because the spines only transit.")])

U(id=52, level=3, area="BGP", src="Day 4 U12 (aggregation)", kind="RUN", lab="bootcamp", mins=20,
  title="Prefix aggregation",
  goal="Summarize leaf2's two host /24s into one /23 to shrink the spine routing table.",
  steps=["`make solve P=05`.", "On leaf2: `nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23`.", "172.16.28.0/23 appears on spine3."],
  base="p05-bgp-unnumbered", setup={"leaf2": ["nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23"]}, wait=15,
  checks=[("spine3", "vtysh -c 'show ip route bgp'", r"172\.16\.28\.0/23", "spine3 receives the /23 aggregate")],
  qa=[("What is the trade-off of aggregation?", "A smaller routing table, but the failure of specific prefixes is hidden (blackhole when a member dies).")])

U(id=53, level=3, area="VXLAN", src="Day 4 U14 (VXLAN)", kind="RUN", lab="bootcamp", mins=30,
  title="Static VXLAN with head-end replication",
  goal="Bridge L2 between the leaves with VXLAN and no EVPN: the VTEP list is written by hand and MACs are learned in the data plane.",
  steps=["Start from the P05 underlay (loopbacks reach each other).", "Remove L3 on swp8; swp8 access VLAN 10; VLAN 10 -> VNI 10.",
         "`nve vxlan source address <loopback>`, `nve vxlan mac-learning on`, `flooding head-end-replication <peer loopback>`.", "host1 and host3 in one subnet 10.10.10.0/24: ping."],
  base="p05-bgp-unnumbered", base_hosts=False,
  setup={"leaf1": ["nv unset interface swp8", "nv unset interface swp9", "nv set interface swp8 bridge domain br_default access 10", "nv set bridge domain br_default vlan 10", "nv set nve vxlan source address 172.16.100.1",
                   "nv set nve vxlan mac-learning on", "nv set bridge domain br_default vlan 10 vni 10", "nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.2"],
         "leaf2": ["nv unset interface swp8", "nv unset interface swp9", "nv set interface swp8 bridge domain br_default access 10", "nv set bridge domain br_default vlan 10", "nv set nve vxlan source address 172.16.100.2",
                   "nv set nve vxlan mac-learning on", "nv set bridge domain br_default vlan 10 vni 10", "nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.1"]},
  hosts={"host1": H("10.10.10.1/24"), "host3": H("10.10.10.3/24")}, wait=20,
  checks=[("host1", "ping -c 3 -W 2 10.10.10.3", r" 0% packet loss", "ping across static VXLAN"), ("leaf1", "bridge fdb show dev vxlan10", r"00:00:00:00:00:00 dst 172\.16\.100\.2", "flood entry to leaf2's VTEP")],
  qa=[("What is the weakness of static VXLAN?", "A manual VTEP list (does not scale) and flood-and-learn; EVPN replaces it with a BGP control plane.")])

U(id=54, level=3, area="EVPN", src="Day 4 U15 (EVPN)", kind="RUN", lab="bootcamp", mins=25,
  title="EVPN L2 VNI end to end",
  goal="Build an L2 overlay with EVPN and inspect the VNIs and remote VTEPs.",
  steps=["`make solve P=06`.", "`show evpn vni` on leaf1: VNI 10 and 20 with one remote VTEP.", "Ping host1-host3."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("leaf1", "vtysh -c 'show evpn vni'", r"10\s+L2\s+vxlan10", "VNI 10 L2 exists"), ("leaf1", "vtysh -c 'show evpn vni'", r"20\s+L2\s+vxlan20", "VNI 20 L2 exists"), ("host1", "ping -c 2 -W 2 172.16.10.28", r" 0% packet loss", "host1 to host3 over VNI 10")],
  qa=[("What is the difference from static VXLAN?", "VTEPs and MACs are advertised through BGP EVPN (Type-3/Type-2); there is no manual list and flooding is limited.")])

U(id=55, level=3, area="EVPN", src="Day 4 lab guide P6", kind="RUN", lab="bootcamp", mins=20,
  title="Different VLANs per leaf, same VNI",
  goal="Show that VLANs are local and the VNI is global.",
  steps=["`make solve P=06`.", "leaf1: VNI 10 = VLAN 10; leaf2: VNI 10 = VLAN 100.", "Compare `bridge vlan show dev vxlan10` on both leaves (the PVID VLAN on the VXLAN port)."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("leaf1", "bridge vlan show dev vxlan10", r"\b10 PVID", "leaf1: vxlan10 (VNI 10) maps VLAN 10"), ("leaf2", "bridge vlan show dev vxlan10", r"\b100 PVID", "leaf2: vxlan10 (VNI 10) maps VLAN 100")],
  qa=[("Why is this useful in operations?", "Every rack/leaf can use its own VLAN IDs without clashes; only the VNI has to be consistent.")])

U(id=56, level=3, area="EVPN", src="Day 4 U15 (route type)", kind="RUN", lab="bootcamp", mins=20,
  title="EVPN route types: Type-2 and Type-3",
  goal="Recognize MAC/IP routes (Type-2) and inclusive multicast routes (Type-3).",
  steps=["`make solve P=06`, ping between hosts.", "`show bgp l2vpn evpn route type macip` (Type-2).", "`... type multicast` (Type-3)."],
  base="p06-vxlan-evpn", wait=20,
  pre=[("host1", "ping -c 2 -W 2 172.16.10.28 >/dev/null 2>&1; true")],
  checks=[("leaf1", "vtysh -c 'show bgp l2vpn evpn route type macip'", r"\[2\]", "Type-2 route (MAC/IP)"), ("leaf1", "vtysh -c 'show bgp l2vpn evpn route type multicast'", r"\[3\]", "Type-3 route (flood list)")],
  qa=[("What does Type-3 do?", "It announces the VTEPs taking part in a VNI so BUM flooding is only sent to the relevant VTEPs (head-end replication).")])

U(id=57, level=3, area="Multi-tenant", src="Day 1 U2 (multi-tenancy), Day 4 U15", kind="RUN", lab="bootcamp", mins=25,
  title="Two tenants with the same subnet (overlapping IPs)",
  goal="Separate two tenants with different VNIs even though both use 192.168.1.0/24.",
  steps=["`make uc UC=2 A=up` (or run the verification below).", "host1/host3 = tenant A (VNI 5100), host2/host4 = tenant B (VNI 5200).", "host1 cannot reach host4 although they share a subnet."],
  base="uc2-tenancy", wait=25,
  checks=[("host1", "ping -c 2 -W 2 192.168.1.13", r" 0% packet loss", "tenant A reaches itself"), ("host2", "ping -c 2 -W 2 192.168.1.14", r" 0% packet loss", "tenant B reaches itself"),
          ("host1", "ping -c 2 -W 1 192.168.1.14", r" 100% packet loss", "isolation between tenants")],
  qa=[("Why does ARP not leak between tenants?", "Broadcast is limited to the VNI domain; a different VNI means a different L2 domain.")])

U(id=58, level=3, area="VXLAN", src="Day 4 U14 (overhead VXLAN)", kind="RUN", lab="bootcamp", mins=20,
  title="MTU and jumbo frames across VXLAN",
  goal="Prove that a 9000-byte jumbo ping passes through the overlay (50 bytes of overhead).",
  steps=["`make solve P=06`; set the host MTU to 9000.", "`ping -M do -s 8972 172.16.10.28` from host1."],
  base="p06-vxlan-evpn", hosts={"host1": "ip link set eth2 mtu 9000", "host3": "ip link set eth2 mtu 9000"}, wait=20,
  checks=[("host1", "ping -c 2 -W 2 -M do -s 8972 172.16.10.28", r" 0% packet loss", "a 9000-byte packet passes through VXLAN"), ("leaf1", "ip -d link show vxlan10", r"mtu 9166", "vxlan10 MTU = 9166 (9216 - 50)")],
  qa=[("Where does 9166 come from?", "The 9216 underlay MTU minus the 50 bytes of VXLAN overhead (outer IP 20 + UDP 8 + VXLAN 8 + inner Ethernet 14).")])

U(id=59, level=3, area="VXLAN", src="Day 4 U14", kind="RUN", lab="bootcamp", mins=20,
  title="Observing BUM flooding in VXLAN",
  goal="Capture UDP 4789 traffic and understand the encapsulation.",
  steps=["`make solve P=06`.", "On leaf1: `tcpdump -ni any udp port 4789` while pinging host1-host3.", "Look at the VXLAN packets with VNI 10."],
  base="p06-vxlan-evpn", wait=20,
  checks=[("local", "(docker exec %sleaf1 timeout 8 tcpdump -ni any -c 2 udp port 4789 2>&1 | grep -c VXLAN) & sleep 1; docker exec %shost1 ping -c 3 -W 1 172.16.10.28 >/dev/null; wait" % (B, B), r"^[1-9]", "VXLAN packets are visible in the underlay")],
  qa=[("Which UDP port does VXLAN use?", "4789 (IANA).")])

U(id=60, level=3, area="AI fabric", src="Day 1 U2 (rail-optimized), Day 2 U2", kind="RUN", lab="uc1", mins=30,
  title="Rail fabric: BGP and BFD ready",
  goal="Make sure the rail-optimized underlay (4 rail leaves, 2 spines) is fully up.",
  steps=["`make uc UC=1 A=up` and wait about 20 seconds.", "Every leaf: 2 peers; spines: 4 peers; BFD up."],
  checks=[("uc1:leaf1", "vtysh -c 'show bgp summary json' | jq '[.ipv4Unicast.peers[] | select(.state==\"Established\")] | length'", r"^2$", "leaf1: 2 uplinks Established"), ("uc1:spine1", "vtysh -c 'show bgp summary json' | jq '[.ipv4Unicast.peers[] | select(.state==\"Established\")] | length'", r"^4$", "spine1: 4 peers Established"),
          ("uc1:leaf1", "vtysh -c 'show bfd peers brief'", r"\bup\b", "BFD up")],
  qa=[("Why 4 rail leaves and not 2?", "One leaf per rail: NIC N of every server always goes to leaf N, so rail-aligned traffic stays local to one leaf.")])

U(id=61, level=3, area="AI fabric", src="Day 1 U2 (8 rails)", kind="RUN", lab="uc1", mins=20,
  title="Rail-local vs cross-rail: hop count",
  goal="Prove that the rail-local path is 1 leaf hop and the cross-rail path is 3 hops (leaf-spine-leaf).",
  steps=["`traceroute -n -s 10.1.1.1 10.1.2.1` from gpu1.", "`traceroute -n -s 10.1.1.1 10.2.2.1`."],
  checks=[("uc1:gpu1", "traceroute -n -w 1 -s 10.1.1.1 10.1.2.1", r"(?m)^\s*2\s+10\.1\.2\.1", "rail-local: the destination is at hop 2 (only leaf1 in between)"),
          ("uc1:gpu1", "traceroute -n -w 1 -s 10.1.1.1 10.2.2.1", r"(?m)^\s*4\s+10\.2\.2\.1", "cross-rail: the destination is at hop 4 (leaf, spine, leaf)")],
  qa=[("What is the impact on NCCL?", "Rail-aligned traffic takes the shortest path; cross-rail traffic loads the spines and adds latency.")])

U(id=62, level=3, area="AI fabric", src="Day 1 U2 (multi-NIC HGX)", kind="RUN", lab="uc1", mins=20,
  title="Policy routing on a multi-NIC GPU server",
  goal="Understand why a server with 4 NICs needs an `ip rule` per source address.",
  steps=["`ip rule` and `ip route show table 101` on gpu1.", "Without the rules, replies can leave through the wrong NIC."],
  checks=[("uc1:gpu1", "ip rule", r"from 10\.1\.1\.1 lookup 101", "a rule per NIC1 source"), ("uc1:gpu1", "ip route show table 101", r"default via 10\.1\.1\.0 dev eth1", "table 101 default via leaf1")],
  qa=[("Why does a single default route fail on a multi-NIC host?", "Replies use the main table so they can leave through another NIC (asymmetric) and get dropped by rp_filter or end up on the wrong rail.")])

U(id=63, level=3, area="AI fabric", src="Day 1 U2 (ECMP), AI lab", kind="RUN", lab="bootcamp", mins=25,
  title="ECMP polarization with elephant flows",
  goal="Measure the distribution of 16 flows between two servers with L3 vs L4 hashing.",
  steps=["`make solve P=05`.", "`python3 validation/usecases.py uc3-ecmp`.", "L3 hash: one uplink carries almost 100%; L4 hash: the flows spread."],
  base="p05-bgp-unnumbered", wait=20, timeout=120,
  checks=[("local", UC + "uc3-ecmp", r"L3 hash.*(100\.0%|9\d\.\d%)", "the L3 hash polarizes"), ("local", UC + "uc3-ecmp", r"L4 hash.*(?:[2-7]\d\.\d)%.*(?:[2-7]\d\.\d)%", "the L4 hash distributes")],
  qa=[("How do vendors fight polarization?", "Flowlet/dynamic load balancing, adaptive routing or packet spraying in silicon.")])

U(id=64, level=3, area="InfiniBand", src="Day 2 U2 (SM), ibsim", kind="RUN", lab="ib", fresh=True, mins=20,
  title="InfiniBand: link failure and SM rerouting",
  goal="Cut the leaf01-spine01 uplink and watch the SM reprogram the LFT.",
  steps=["`make uc UC=4 A=break`.", "Every remote destination now exits through port 22.", "`make uc UC=4 A=restore`."],
  checks=[("local", UC + "uc4-break", r"spine02", "the new path goes through spine02"), ("local", UC + "uc4-break", r"leaf01 LFT: \{[^}]*22: 1\d", "port 22 carries the destinations that were split before")],
  post=[("local", UC + "uc4-restore")], timeout=60,
  qa=[("Why is a re-sweep needed?", "The SM recomputes routing after a topology change (triggered by SIGHUP in this lab).")])

U(id=65, level=3, area="InfiniBand", src="Day 2 U2 (routing engine)", kind="RUN", lab="ib", ib_routing="updn", mins=20,
  title="InfiniBand: the updn routing engine",
  goal="Run OpenSM with the Up/Down routing engine and make sure the LFT is programmed.",
  steps=["Restart the simulator: `docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`.", "Check the OpenSM log and `ibroute 2`."],
  checks=[("ibsim", "ps -eo args | grep opensm | grep -c 'routing_engine updn'", r"^[1-9]", "OpenSM runs with the updn routing engine"), ("ib:", "sminfo", r"SMINFO_MASTER", "SM master"), ("ib:", "ibroute 2 | grep -c '^0x'", r"^2\d$", "LFT programmed")],
  qa=[("When to choose ftree vs updn?", "ftree for a regular fat tree (better performance); updn is general-purpose for irregular topologies and deadlock-free.")])

U(id=66, level=3, area="InfiniBand", src="Day 2 U3 (ibdiagnet counters)", kind="RUN", lab="ib", fresh=True, mins=20,
  title="InfiniBand: finding a problem port from counters",
  goal="Inject errors on one port and detect them with perfquery.",
  steps=["`docker exec ncp-ibsim ibsim-cmd PerformanceSet '\"leaf01\"[1]' PortCounters.SymbolErrorCounter=900`.", "`perfquery 2 1`: SymbolErrorCounter 900."],
  pre=[("ibsim", "ibsim-cmd PerformanceSet '\"leaf01\"[1]' PortCounters.SymbolErrorCounter=900 >/dev/null")],
  checks=[("ib:", "perfquery 2 1", r"SymbolErrorCounter:\.+900", "the error counter is visible"), ("ib:", "perfquery 2 2", r"SymbolErrorCounter:\.+0\b", "other ports are clean")],
  qa=[("What is the field action?", "Clear the counters (`ibdiagnet -pc`), wait and see whether they rise again; reseat/replace the cable or transceiver and repeat.")])

U(id=67, level=3, area="InfiniBand", src="Day 2 U4 (UFM topology compare)", kind="RUN", lab="ib", fresh=True, mins=25,
  title="InfiniBand: comparing topology snapshots",
  goal="Mimic topology compare: snapshot before and after a link failure, then diff.",
  steps=["`ibnetdiscover > a.topo`.", "Cut a link (ibsim Unlink), re-sweep the SM.", "`ibnetdiscover > b.topo`, then `diff a.topo b.topo`."],
  checks=[("ib:", "ibnetdiscover > /tmp/a.topo; ibsim-cmd Unlink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm; sleep 6; ibnetdiscover > /tmp/b.topo; diff /tmp/a.topo /tmp/b.topo | grep -c '^[<>]'", r"^[1-9]", "the topology diff shows the change")],
  post=[("ibsim", "ibsim-cmd ReLink '\"leaf01\"[21]' >/dev/null; pkill -HUP opensm")],
  qa=[("Which UFM feature is equivalent?", "Topology Compare: a master topology is stored as the reference and compared daily or on demand.")])

U(id=68, level=3, area="InfiniBand", src="Day 2 U3 (ibdiagnet)", kind="DRILL", mins=25,
  title="Drill: the ibdiagnet fabric debug flow",
  goal="Memorize the debug process and how to read the ibdiagnet summary (a proprietary tool, not in the simulator).",
  steps=["Write the 5-step debug order, then compare with the key."],
  drill=[("ibdiagnet -pc", "Step 1: clear all counters and start the test."), ("(wait 30-60 minutes while running MPI traffic on all nodes)", "Step 2: give errors time to appear."),
         ("ibdiagnet -ls 50 -lw 4x -P all=1", "Step 3: check errors above the threshold; verify link speed/width."), ("(fix: reseat or replace the cable, switch port, or HCA)", "Step 4: fix the problem links."),
         ("repeat from step 1", "Step 5: repeat until the fabric is clean.")],
  qa=[("What is in the default output?", "ibdiagnet.log, .lst (nodes/ports/links), .fdbs (forwarding tables), .sm, .pm (counters), .pkey, .db_csv."), ("What do the severities mean?", "I = informational, W = warning, E = error.")])

U(id=69, level=3, area="Design", src="Day 1 U2 (2K rail pod)", kind="CALC", mins=15,
  title="Two-tier fat tree capacity",
  goal="Compute the maximum endpoint count of a non-blocking two-tier fat tree built from 64-port switches.",
  steps=["Leaf: 32 ports down, 32 up.", "Spine: 64 ports; the maximum number of leaves = 64.", "Endpoints = leaves x 32."],
  calc="64*32", expect=2048, solution="64 leaves x 32 downlinks = 2048 endpoints (equal to one 2K rail POD per rail)",
  qa=[("How do you scale beyond that?", "Add a core tier (three tiers) or use many PODs as in the 8 POD x 2K rail design.")])

U(id=70, level=3, area="MIG", src="Day 1 U4 (mig-parted config)", kind="RUN", lab="bootcamp", mins=20,
  title="Writing and validating a mig-parted configuration",
  goal="Write a MIG Partition Editor config.yaml and check its skeleton automatically.",
  steps=["Create a config with the labels `all-disabled` and `all-1g.5gb`.", "Validate: `mig-configs` -> label -> devices, mig-enabled, mig-devices."],
  solution="""version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7""",
  checks=[("leaf1", """cat > /tmp/mig.yaml <<'EOF'
version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7
EOF
python3 - <<'PY'
import yaml
d = yaml.safe_load(open('/tmp/mig.yaml'))
assert d['version'] == 'v1'
for name, cfgs in d['mig-configs'].items():
    for c in cfgs:
        assert 'devices' in c and 'mig-enabled' in c
        if c['mig-enabled']:
            assert sum(c['mig-devices'].values()) <= 7
print('VALID', sorted(d['mig-configs']))
PY""", r"VALID", "the mig-parted YAML skeleton is valid")],
  qa=[("Which command applies it?", "`sudo nvidia-mig-parted apply -f config.yaml -c all-1g.5gb`; MIG Manager makes it persistent across reboots.")])
