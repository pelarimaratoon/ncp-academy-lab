"""Translate the NVUE-style config tree into an ordered list of iproute2 commands.

The plan is *stateless*: it first removes everything nv-lite manages (bridges, bonds, VRFs, VXLAN,
VLAN and macvlan devices, addresses on swp/lo) and then rebuilds it from the config.  That makes
`nv config apply` deterministic at the price of a short traffic interruption (see docs/nv-lite.md);
real NVUE applies a minimal diff.
"""
from __future__ import annotations

import shlex
from dataclasses import dataclass
from typing import Any, Dict, List, Set

from .idlist import natural_key
from .validate import BRIDGE, vrf_names


class RenderError(Exception):
    pass


@dataclass
class Cmd:
    argv: List[str]
    ignore_errors: bool = False

    def __str__(self) -> str:
        return " ".join(shlex.quote(a) for a in self.argv)


DEFAULT_MTU = "9216"
VXLAN_MTU = "9166"
VRR_DEFAULT_MAC = "00:00:5e:00:01:01"
UNREACHABLE_METRIC = "4278198272"
MANAGED_RANK = {"macvlan": 0, "vlan": 1, "vxlan": 2, "bridge": 3, "bond": 4, "vrf": 5}
SYSCTLS = (
    "net.ipv4.ip_forward=1",
    "net.ipv6.conf.all.forwarding=1",
    "net.ipv4.conf.all.rp_filter=0",
    "net.ipv4.conf.default.rp_filter=0",
    "net.ipv4.fib_multipath_hash_policy=1",
    "net.ipv6.fib_multipath_hash_policy=1",
)


def _addresses(entry: Dict[str, Any]) -> List[str]:
    return sorted(a for a in entry.get("ip", {}).get("address", {}) if a not in ("dhcp", "dhcp6"))


def _tenant_vrf(entry: Dict[str, Any]) -> str:
    vrf = entry.get("ip", {}).get("vrf", "")
    return "" if vrf in ("", "default", "mgmt") else vrf


def vrf_tables(cfg: Dict[str, Any]) -> Dict[str, str]:
    """Kernel routing-table id per VRF (explicit 'table N' or auto from 1001)."""
    tables: Dict[str, str] = {}
    used: Set[str] = set()
    for name in vrf_names(cfg):
        t = cfg.get("vrf", {}).get(name, {}).get("table")
        if t and t != "auto":
            tables[name] = t
            used.add(t)
    nxt = 1001
    for name in vrf_names(cfg):
        if name in tables:
            continue
        while str(nxt) in used:
            nxt += 1
        tables[name] = str(nxt)
        used.add(str(nxt))
        nxt += 1
    return tables


def build_plan(cfg: Dict[str, Any], facts: Dict[str, Any]) -> List[Cmd]:
    plan: List[Cmd] = []

    def run(prog: str, *args: str, ignore: bool = False) -> None:
        plan.append(Cmd([prog] + [str(a) for a in args], ignore))

    def ip(*args: str, ignore: bool = False) -> None:
        run("ip", *args, ignore=ignore)

    sysmac = (facts.get("sysmac") or "44:38:39:be:ef:aa").lower()
    ifaces: Dict[str, Any] = cfg.get("interface", {})
    bcfg: Dict[str, Any] = cfg.get("bridge", {}).get("domain", {}).get(BRIDGE, {})
    nve = cfg.get("nve", {}).get("vxlan", {})
    vxlan_on = nve.get("enable", "on") == "on"
    vtep_ip = nve.get("source", {}).get("address")
    vrfs = vrf_names(cfg)
    tables = vrf_tables(cfg)

    swps = sorted((n for n, e in ifaces.items() if e.get("type") == "swp"), key=natural_key)
    bonds = sorted((n for n, e in ifaces.items() if e.get("type") == "bond"), key=natural_key)
    svis = sorted((n for n, e in ifaces.items() if e.get("type") == "svi"), key=natural_key)
    bond_members = {m: b for b in bonds for m in ifaces[b].get("bond", {}).get("member", {})}
    bridged = sorted((n for n, e in ifaces.items()
                      if e.get("type") in ("swp", "bond") and BRIDGE in e.get("bridge", {}).get("domain", {})),
                     key=natural_key)

    # 0. reset everything nv-lite manages
    managed = [l for l in facts.get("links", []) if l.get("kind") in MANAGED_RANK]
    for link in sorted(managed, key=lambda l: MANAGED_RANK[l["kind"]]):
        ip("link", "del", link["ifname"], ignore=True)
    for swp in facts.get("swps", []):
        ip("link", "set", swp, "nomaster", ignore=True)
        ip("addr", "flush", "dev", swp, "scope", "global", ignore=True)
        ip("link", "set", swp, "down", ignore=True)
    ip("addr", "flush", "dev", "lo", "scope", "global", ignore=True)

    # 1. kernel knobs
    for kv in SYSCTLS:
        run("sysctl", "-w", kv, ignore=True)

    # 2. loopback addresses and VRF devices
    for addr in _addresses(ifaces.get("lo", {})):
        ip("addr", "add", addr, "dev", "lo")
    for name in vrfs:
        ip("link", "add", name, "type", "vrf", "table", tables[name])
        ip("link", "set", name, "up")
        ip("route", "add", "vrf", name, "unreachable", "default", "metric", UNREACHABLE_METRIC, ignore=True)
        ip("-6", "route", "add", "vrf", name, "unreachable", "default", "metric", UNREACHABLE_METRIC, ignore=True)

    # 3. physical port MTU
    for swp in swps:
        ip("link", "set", swp, "mtu", ifaces[swp].get("link", {}).get("mtu", DEFAULT_MTU), ignore=True)

    # 4. bonds
    for name in bonds:
        e = ifaces[name]
        bond = e.get("bond", {})
        static = bond.get("mode") == "static"
        args = ["link", "add", name, "type", "bond", "mode", "balance-xor" if static else "802.3ad",
                "miimon", "100", "xmit_hash_policy", "layer3+4"]
        if not static:
            args += ["lacp_rate", bond.get("lacp-rate", "fast")]
        ip(*args)
        ip("link", "set", name, "mtu", e.get("link", {}).get("mtu", DEFAULT_MTU), ignore=True)
        for member in sorted(bond.get("member", {}), key=natural_key):
            ip("link", "set", member, "down", ignore=True)
            ip("link", "set", member, "master", name)
        if e.get("link", {}).get("state") != "down":
            ip("link", "set", name, "up")

    # 5. VLAN-aware bridge
    def port_vlans(entry: Dict[str, Any]) -> Dict[str, Any]:
        dom = entry.get("bridge", {}).get("domain", {}).get(BRIDGE, {})
        if dom.get("access"):
            return {"tagged": [], "untagged": int(dom["access"])}
        tagged = sorted(int(v) for v in dom.get("vlan", {}))
        if not tagged:
            tagged = sorted(int(v) for v in bcfg.get("vlan", {}))
        u = dom.get("untagged") or bcfg.get("untagged") or "1"
        untagged = None if u == "none" else int(u)
        return {"tagged": [v for v in tagged if v != untagged], "untagged": untagged}

    domain_vlans = set(int(v) for v in bcfg.get("vlan", {}))
    all_vlans: Set[int] = set(domain_vlans)
    pv = {p: port_vlans(ifaces[p]) for p in bridged}
    for spec in pv.values():
        all_vlans.update(spec["tagged"])
        if spec["untagged"]:
            all_vlans.add(spec["untagged"])
    for s in svis:
        all_vlans.add(int(ifaces[s]["vlan"]))
    vlan_vni: Dict[str, str] = {}
    for vlan, v in bcfg.get("vlan", {}).items():
        vnis = sorted(v.get("vni", {}), key=int) if isinstance(v, dict) else []
        if vnis:
            vlan_vni[vlan] = vnis[0]

    if bridged or svis or vlan_vni or domain_vlans:
        stp = bcfg.get("stp", {})
        args = ["link", "add", BRIDGE, "type", "bridge", "vlan_filtering", "1", "vlan_default_pvid", "0"]
        # STP is on by default like Cumulus (kernel STP, fast timers) - except when VNIs exist: the kernel
        # would run STP on the VXLAN ports and block them, while Cumulus keeps VXLAN ports out of STP.
        if not vlan_vni and stp.get("state", "up") != "down":
            args += ["stp_state", "1", "forward_delay", "400", "hello_time", "100", "max_age", "600"]
            if stp.get("priority"):
                args += ["priority", stp["priority"]]
        ip(*args)
        ip("link", "set", BRIDGE, "address", bcfg.get("mac-address", sysmac))
        for p in bridged:
            ip("link", "set", p, "master", BRIDGE)
            for vid in pv[p]["tagged"]:
                run("bridge", "vlan", "add", "dev", p, "vid", str(vid))
            if pv[p]["untagged"]:
                run("bridge", "vlan", "add", "dev", p, "vid", str(pv[p]["untagged"]), "pvid", "untagged")
        for vid in sorted(all_vlans):
            run("bridge", "vlan", "add", "dev", BRIDGE, "vid", str(vid), "self")
        ip("link", "set", BRIDGE, "up")

    # 6. bring ports up; routed ports get VRF + addresses
    for swp in swps:
        e = ifaces[swp]
        routed = swp not in bond_members and swp not in bridged
        if routed and _tenant_vrf(e):
            ip("link", "set", swp, "master", _tenant_vrf(e))
        if e.get("link", {}).get("state") != "down":
            ip("link", "set", swp, "up")
        if routed:
            for addr in _addresses(e):
                ip("addr", "add", addr, "dev", swp)
    for name in bonds:
        if name not in bridged:
            e = ifaces[name]
            if _tenant_vrf(e):
                ip("link", "set", name, "master", _tenant_vrf(e))
            for addr in _addresses(e):
                ip("addr", "add", addr, "dev", name)

    # 7. SVIs and VRR
    vrr_on = cfg.get("router", {}).get("vrr", {}).get("enable") != "off"
    for name in svis:
        e = ifaces[name]
        vrf = _tenant_vrf(e)
        ip("link", "add", "link", BRIDGE, "name", name, "type", "vlan", "id", e["vlan"])
        ip("link", "set", name, "address", sysmac)
        if e.get("link", {}).get("mtu"):
            ip("link", "set", name, "mtu", e["link"]["mtu"], ignore=True)
        if vrf:
            ip("link", "set", name, "master", vrf)
        if e.get("link", {}).get("state") != "down":
            ip("link", "set", name, "up")
        for addr in _addresses(e):
            ip("addr", "add", addr, "dev", name)
        vrr = e.get("ip", {}).get("vrr", {})
        vips = sorted(vrr.get("address", {}))
        if vips and vrr.get("state", "up") != "down" and vrr_on:
            vname = "%s-v0" % name
            run("sysctl", "-w", "net.ipv4.conf.%s.arp_ignore=1" % name, ignore=True)
            run("sysctl", "-w", "net.ipv4.conf.%s.arp_announce=2" % name, ignore=True)
            ip("link", "add", vname, "link", name, "type", "macvlan", "mode", "private")
            ip("link", "set", vname, "address", (vrr.get("mac-address") or VRR_DEFAULT_MAC).lower())
            if vrf:
                ip("link", "set", vname, "master", vrf)
            ip("link", "set", vname, "up")
            for vip in vips:
                ip("addr", "add", vip, "dev", vname, "noprefixroute")

    # 8. VXLAN: L2 VNIs, then one L3 VNI per tenant VRF
    if vxlan_on and vtep_ip:
        learning = nve.get("mac-learning") == "on"
        port = nve.get("port", "4789")
        for vlan in sorted(vlan_vni, key=int):
            vni = vlan_vni[vlan]
            vx = "vxlan%s" % vni
            args = ["link", "add", vx, "mtu", nve.get("mtu", VXLAN_MTU), "type", "vxlan", "id", vni,
                    "dstport", port, "local", vtep_ip]
            if not learning:
                args.append("nolearning")
            ip(*args)
            ip("link", "set", vx, "master", BRIDGE)
            run("bridge", "vlan", "add", "dev", vx, "vid", vlan, "pvid", "untagged")
            if nve.get("arp-nd-suppress") == "on":
                run("bridge", "link", "set", "dev", vx, "neigh_suppress", "on", ignore=True)
            ip("link", "set", vx, "up")
            hrep = bcfg.get("vlan", {}).get(vlan, {}).get("vni", {}).get(vni, {}).get("flooding", {})
            for dst in sorted(hrep.get("head-end-replication", {})):
                if dst != "evpn":
                    run("bridge", "fdb", "append", "00:00:00:00:00:00", "dev", vx, "dst", dst)
        for vrf in vrfs:
            for vni in sorted(cfg.get("vrf", {}).get(vrf, {}).get("evpn", {}).get("vni", {}), key=int):
                br, vx = "br%s" % vni, "vxlan%s" % vni
                ip("link", "add", br, "type", "bridge")
                ip("link", "set", br, "address", sysmac)
                ip("link", "set", br, "master", vrf)
                ip("link", "add", vx, "mtu", nve.get("mtu", VXLAN_MTU), "type", "vxlan", "id", vni,
                   "dstport", port, "local", vtep_ip, "nolearning")
                ip("link", "set", vx, "master", br)
                ip("link", "set", br, "up")
                ip("link", "set", vx, "up")

    # 9. QoS: ECN marking (RED) on every swp. Linux has no PFC on veth, so `qos pfc` is accepted and
    #    recorded but not enforced. `interface swpN qos shaper rate <Mbit/s>` is an nv-lite lab extension
    #    that creates a bottleneck so that queues build and ECN has something to do.
    qos = cfg.get("qos", {})
    cc = qos.get("congestion-control", {})
    ecn_on = cc.get("ecn") == "on"
    for swp in swps:
        rate = ifaces[swp].get("qos", {}).get("shaper", {}).get("rate")
        run("tc", "qdisc", "del", "dev", swp, "root", ignore=True)
        if not rate and not ecn_on:
            continue
        mbit = int(rate or 10000)
        lo = int(cc.get("min-threshold", 30000))
        hi = int(cc.get("max-threshold", 90000))
        prob = int(cc.get("probability", 2)) / 100.0
        run("tc", "qdisc", "add", "dev", swp, "root", "handle", "1:", "htb", "default", "10")
        run("tc", "class", "add", "dev", swp, "parent", "1:", "classid", "1:10", "htb", "rate", "%dmbit" % mbit)
        if ecn_on:
            run("tc", "qdisc", "add", "dev", swp, "parent", "1:10", "handle", "10:", "red", "limit", str(max(hi * 4, 400000)),
                "min", str(lo), "max", str(hi), "avpkt", "1000", "burst", str(max(1, (2 * lo + hi) // (3 * 1000))),
                "probability", "%.3f" % prob, "ecn", "bandwidth", "%dmbit" % mbit)
    return plan
