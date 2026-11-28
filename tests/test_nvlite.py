"""Unit tests for nv-lite (stdlib only; run: python3 -m unittest discover -s tests -v)."""
import os
import shlex
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "images", "cumulus-lite"))

from nvlite import idlist, render_frr, render_linux, schema, tree, validate  # noqa: E402


def build(lines):
    cfg = tree.Config()
    for line in lines:
        toks = shlex.split(line)
        assert toks[0] == "nv", line
        cfg.apply(toks[1], schema.parse(toks[2:], toks[1]))
    return cfg


LEAF1_BGP = [
    "nv set system hostname leaf1",
    "nv set interface lo ip address 172.16.100.1/32",
    "nv set interface swp1-2",
    "nv set router bgp autonomous-system 65101",
    "nv set router bgp router-id 172.16.100.1",
    "nv set vrf default router bgp neighbor swp1 remote-as external",
    "nv set vrf default router bgp neighbor swp2 remote-as external",
    "nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32",
]

LEAF1_EVPN = LEAF1_BGP + [
    "nv set interface swp8 bridge domain br_default access 10",
    "nv set interface swp9 bridge domain br_default access 20",
    "nv set bridge domain br_default vlan 10,20",
    "nv set nve vxlan source address 172.16.100.1",
    "nv set bridge domain br_default vlan 10 vni 10",
    "nv set bridge domain br_default vlan 20 vni 20",
    "nv set evpn enable on",
    "nv set vrf default router bgp address-family l2vpn-evpn enable on",
    "nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on",
    "nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on",
]

FACTS = {"sysmac": "44:38:39:00:00:01", "swps": ["swp%d" % i for i in range(1, 10)],
         "links": [{"ifname": "br_default", "kind": "bridge"}, {"ifname": "vlan10", "kind": "vlan"}],
         "vrf_supported": True}


class IdList(unittest.TestCase):
    def test_expand(self):
        self.assertEqual(idlist.expand("swp1-2,5-6,8-9"), ["swp1", "swp2", "swp5", "swp6", "swp8", "swp9"])
        self.assertEqual(idlist.expand("10,20"), ["10", "20"])
        self.assertEqual(idlist.expand("1-3"), ["1", "2", "3"])
        self.assertEqual(idlist.expand("swp16s0-3"), ["swp16s0", "swp16s1", "swp16s2", "swp16s3"])
        self.assertEqual(idlist.expand("swp1,swp2,swp5"), ["swp1", "swp2", "swp5"])

    def test_compact_roundtrip(self):
        names = ["swp1", "swp2", "swp5", "swp6", "swp8", "swp9"]
        self.assertEqual(idlist.compact(names), "swp1-2,5-6,8-9")
        self.assertEqual(idlist.expand(idlist.compact(names)), names)

    def test_try_expand_key(self):
        self.assertIsNone(idlist.try_expand_key("br_default"))
        self.assertIsNone(idlist.try_expand_key("172.16.10.252/24"))
        self.assertEqual(idlist.try_expand_key("swp1-2"), ["swp1", "swp2"])


class Parse(unittest.TestCase):
    # Commands taken from the course units / lab guide.
    OK = [
        "nv set bridge domain br_default stp priority 4096",
        "nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 10.10.10.2",
        "nv set interface bond1 bond member swp1",
        "nv set interface bond1 bond mlag id 13",
        "nv set interface bond56 bond member swp5-6",
        "nv set interface bond56 bond mode static",
        "nv set interface eth0 ip address dhcp",
        "nv set interface swp1 bridge domain br_default untagged none",
        "nv set interface swp1 link mtu 9000",
        "nv set interface swp1 link speed 10G",
        "nv set interface swp1 link state down",
        "nv set interface swp8 bridge domain br_default stp admin-edge on",
        "nv set interface vlan10 ip vrf A1",
        "nv set interface vlan10 ip vrr address 172.16.10.254/24",
        "nv set interface vlan10 ip vrr mac-address 00:00:00:AA:00:10",
        "nv set interface vlan2 ip vrr state up",
        "nv set mlag backup 192.168.200.4 vrf mgmt",
        "nv set mlag peer-ip linklocal",
        "nv set nve vxlan mac-learning on",
        "nv set vrf A1 evpn vni 4001",
        "nv set vrf default router bgp neighbor 172.16.13.3 peer-group SPINE",
        "nv set vrf default router bgp neighbor 172.16.13.3 remote-as 65100",
        "nv set vrf default router bgp peer-group SPINE timers connection-retry 30",
        "nv set vrf default router bgp router-id 172.16.100.1",
        "nv unset interface swp5-6",
        "nv unset interface swp3 ip address",
        "nv unset mlag peer-ip",
    ]

    def test_course_commands_parse(self):
        for line in self.OK:
            toks = shlex.split(line)
            schema.parse(toks[2:], toks[1])

    def test_errors_are_helpful(self):
        for bad in ("nv set interface swp1 link mtu 99999", "nv set interface swp1 nonsense",
                    "nv set interface swp1 ip address 10.0.0.1", "nv set router bgp autonomous-system"):
            toks = shlex.split(bad)
            with self.assertRaises(schema.SchemaError):
                schema.parse(toks[2:], toks[1])
        with self.assertRaises(schema.SchemaError) as cm:
            schema.parse(["interface", "swp1", "link", "bogus"], "set")
        self.assertIn("Valid:", str(cm.exception))

    def test_complete(self):
        self.assertIn("mtu", schema.complete(["interface", "swp1", "link"]))


class Tree(unittest.TestCase):
    def test_interface_type_inferred_and_diff_compacts(self):
        cfg = build(["nv set interface swp1,swp2,swp5,swp6,swp8,swp9"])
        s, u = tree.diff_trees({}, cfg.data)
        self.assertEqual(tree.dump_patch(s, u), "- set:\n    interface:\n      swp1-2,5-6,8-9:\n        type: swp")

    def test_unset_prunes_containers_but_keeps_interface(self):
        cfg = build(["nv set interface swp3 ip address 10.0.0.1/24"])
        cfg.apply("unset", schema.parse(["interface", "swp3", "ip", "address"], "unset"))
        self.assertEqual(cfg.data, {"interface": {"swp3": {"type": "swp"}}})
        cfg.apply("unset", schema.parse(["interface", "swp3"], "unset"))
        self.assertEqual(cfg.data, {})

    def test_svi_gets_type_and_vlan(self):
        cfg = build(["nv set interface vlan10 ip address 172.16.10.252/24"])
        self.assertEqual(cfg.data["interface"]["vlan10"]["type"], "svi")
        self.assertEqual(cfg.data["interface"]["vlan10"]["vlan"], "10")

    def test_patch_expands_range_keys(self):
        data = tree.apply_patch({}, [{"set": {"interface": {"swp1-2": {"type": "swp"}}}}])
        self.assertEqual(sorted(data["interface"]), ["swp1", "swp2"])
        data = tree.apply_patch(data, [{"unset": {"interface": {"swp2": {}}}}])
        self.assertEqual(sorted(data["interface"]), ["swp1"])

    def test_yaml_quotes_only_when_needed(self):
        self.assertEqual(tree.dump_yaml({"a": {"mac": "00:00:5e:00:01:01", "on": "on", "k": "x: y"}}),
                         "a:\n  k: 'x: y'\n  mac: 00:00:5e:00:01:01\n  on: on")


class RenderFrr(unittest.TestCase):
    def test_unnumbered_underlay(self):
        text = render_frr.build_frr(build(LEAF1_BGP).data, "leaf1")
        for needle in ("router bgp 65101", " bgp router-id 172.16.100.1", " no bgp ebgp-requires-policy",
                       " neighbor swp1 interface remote-as external", " neighbor swp2 interface remote-as external",
                       "  network 172.16.100.1/32", "  maximum-paths 64"):
            self.assertIn(needle, text)
        self.assertNotIn("l2vpn evpn", text)

    def test_evpn_l2(self):
        text = render_frr.build_frr(build(LEAF1_EVPN).data, "leaf1")
        self.assertIn(" address-family l2vpn evpn\n  neighbor swp1 activate\n  neighbor swp2 activate\n  advertise-all-vni", text)

    def test_l3vni_vrf_instance(self):
        cfg = build(LEAF1_EVPN + ["nv set vrf NVIDIA evpn vni 4001", "nv set interface vlan10 ip vrf NVIDIA"])
        text = render_frr.build_frr(cfg.data, "leaf1")
        self.assertIn("vrf NVIDIA\n vni 4001\nexit-vrf", text)
        self.assertIn("router bgp 65101 vrf NVIDIA", text)
        self.assertIn("  advertise ipv4 unicast", text)

    def test_peer_group(self):
        cfg = build(["nv set router bgp autonomous-system 65101",
                     "nv set vrf default router bgp peer-group SPINE remote-as external",
                     "nv set vrf default router bgp neighbor swp1 peer-group SPINE"])
        text = render_frr.build_frr(cfg.data, "leaf1")
        self.assertIn(" neighbor SPINE peer-group", text)
        self.assertIn(" neighbor SPINE remote-as external", text)
        self.assertIn(" neighbor swp1 interface peer-group SPINE", text)


class RenderLinux(unittest.TestCase):
    def plan(self, lines, facts=FACTS):
        cfg = build(lines).data
        errors, _ = validate.validate(cfg, facts)
        self.assertEqual(errors, [])
        return [str(c) for c in render_linux.build_plan(cfg, facts)]

    def test_reset_then_build(self):
        plan = self.plan(LEAF1_BGP)
        self.assertIn("ip link del vlan10", plan)
        self.assertLess(plan.index("ip link del br_default"), plan.index("ip addr add 172.16.100.1/32 dev lo"))
        self.assertIn("ip link set swp1 up", plan)
        self.assertIn("ip link set swp3 down", plan)  # untouched ports stay admin down

    def test_qos_ecn_and_shaper(self):
        plan = self.plan(LEAF1_BGP + ["nv set interface swp1 qos shaper rate 100", "nv set qos congestion-control ecn on",
                                      "nv set qos congestion-control min-threshold 30000", "nv set qos congestion-control max-threshold 90000"])
        self.assertIn("tc class add dev swp1 parent 1: classid 1:10 htb rate 100mbit", plan)
        self.assertTrue(any(c.startswith("tc qdisc add dev swp1 parent 1:10 handle 10: red") and " ecn " in c + " " for c in plan))

    def test_no_qos_no_tc_add(self):
        self.assertFalse(any(c.startswith("tc qdisc add") for c in self.plan(LEAF1_BGP)))

    def test_bridge_vxlan(self):
        plan = self.plan(LEAF1_EVPN)
        self.assertIn("ip link add br_default type bridge vlan_filtering 1 vlan_default_pvid 0", plan)  # VNIs => no kernel STP
        self.assertIn("bridge vlan add dev swp8 vid 10 pvid untagged", plan)
        self.assertIn("ip link add vxlan10 mtu 9166 type vxlan id 10 dstport 4789 local 172.16.100.1 nolearning", plan)
        self.assertIn("bridge vlan add dev vxlan10 vid 10 pvid untagged", plan)
        self.assertLess(plan.index("ip link set swp8 master br_default"), plan.index("ip link add vxlan10 mtu 9166 type vxlan id 10 dstport 4789 local 172.16.100.1 nolearning"))

    def test_vrr_and_vrf(self):
        plan = self.plan(LEAF1_EVPN + [
            "nv set interface vlan10 ip address 172.16.10.252/24",
            "nv set interface vlan10 ip vrr address 172.16.10.254/24",
            "nv set interface vlan10 ip vrr mac-address 00:00:00:00:00:0A",
            "nv set interface vlan10 ip vrf NVIDIA", "nv set vrf NVIDIA evpn vni 4001"])
        self.assertIn("ip link add NVIDIA type vrf table 1001", plan)
        self.assertIn("ip link set vlan10 master NVIDIA", plan)
        self.assertIn("ip link add vlan10-v0 link vlan10 type macvlan mode private", plan)
        self.assertIn("ip link set vlan10-v0 address 00:00:00:00:00:0a", plan)
        self.assertIn("ip addr add 172.16.10.254/24 dev vlan10-v0 noprefixroute", plan)
        self.assertIn("ip link add br4001 type bridge", plan)
        self.assertIn("ip link set br4001 master NVIDIA", plan)

    def test_bond_and_trunk(self):
        plan = self.plan(["nv set interface bond56 bond member swp5-6", "nv set interface bond56 bridge domain br_default",
                          "nv set bridge domain br_default vlan 2-3"])
        self.assertTrue(any(c.startswith("ip link add br_default type bridge vlan_filtering 1 vlan_default_pvid 0 stp_state 1") for c in plan))
        self.assertIn("ip link add bond56 type bond mode 802.3ad miimon 100 xmit_hash_policy layer3+4 lacp_rate fast", plan)
        self.assertIn("ip link set swp5 master bond56", plan)
        self.assertIn("ip link set bond56 master br_default", plan)
        self.assertIn("bridge vlan add dev bond56 vid 2", plan)
        self.assertIn("bridge vlan add dev bond56 vid 1 pvid untagged", plan)


class Validate(unittest.TestCase):
    def test_vrf_needs_kernel_support(self):
        cfg = build(["nv set vrf RED"]).data
        errors, _ = validate.validate(cfg, dict(FACTS, vrf_supported=False))
        self.assertTrue(any("CONFIG_NET_VRF" in e for e in errors))

    def test_mlag_is_warning_not_error(self):
        cfg = build(["nv set mlag priority 1000", "nv set interface bond1 bond member swp1", "nv set interface bond1 bond mlag id 1"]).data
        errors, warnings = validate.validate(cfg, FACTS)
        self.assertEqual(errors, [])
        self.assertTrue(any("not emulated" in w for w in warnings))

    def test_missing_vtep_source(self):
        cfg = build(["nv set bridge domain br_default vlan 10 vni 10"]).data
        errors, _ = validate.validate(cfg, FACTS)
        self.assertTrue(any("source address" in e for e in errors))

    def test_unknown_port(self):
        errors, _ = validate.validate(build(["nv set interface swp40"]).data, FACTS)
        self.assertTrue(any("does not exist" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
