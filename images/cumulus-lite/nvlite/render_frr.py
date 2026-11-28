"""Translate the NVUE-style config tree into an FRR configuration (frr.conf text)."""
from __future__ import annotations

import ipaddress
from typing import Any, Dict, List

from .idlist import natural_key


def _is_ip(text: str) -> bool:
    try:
        ipaddress.ip_address(text)
        return True
    except ValueError:
        return False


def _asn(cfg: Dict[str, Any], vrf: str) -> str:
    bgp = cfg.get("vrf", {}).get(vrf, {}).get("router", {}).get("bgp", {})
    return bgp.get("autonomous-system") or cfg.get("router", {}).get("bgp", {}).get("autonomous-system", "")


def _router_id(cfg: Dict[str, Any], vrf: str) -> str:
    bgp = cfg.get("vrf", {}).get(vrf, {}).get("router", {}).get("bgp", {})
    glob = cfg.get("router", {}).get("bgp", {})
    dflt = cfg.get("vrf", {}).get("default", {}).get("router", {}).get("bgp", {})
    return bgp.get("router-id") or glob.get("router-id") or dflt.get("router-id") or ""


def _peer_lines(name: str, n: Dict[str, Any], is_group: bool, groups: Dict[str, Any]) -> List[str]:
    out: List[str] = []
    numbered = _is_ip(name) or n.get("type") == "numbered"
    pg = n.get("peer-group")
    if is_group:
        out.append(" neighbor %s peer-group" % name)
    elif numbered:
        out.append(" neighbor %s peer-group %s" % (name, pg) if pg else "")
    else:
        out.append(" neighbor %s interface%s" % (name, " peer-group %s" % pg if pg else ""))
    remote = n.get("remote-as")
    if remote:
        if not is_group and not numbered:
            out[-1] = " neighbor %s interface%s remote-as %s" % (name, " peer-group %s" % pg if pg else "", remote)
        else:
            out.append(" neighbor %s remote-as %s" % (name, remote))
    if numbered and not is_group and not pg:
        out[-1] = " neighbor %s remote-as %s" % (name, remote)
    if n.get("description"):
        out.append(" neighbor %s description %s" % (name, n["description"]))
    if n.get("update-source"):
        out.append(" neighbor %s update-source %s" % (name, n["update-source"]))
    if n.get("password"):
        out.append(" neighbor %s password %s" % (name, n["password"]))
    if n.get("passive-mode") == "on":
        out.append(" neighbor %s passive" % name)
    t = n.get("timers", {})
    if t.get("keepalive") or t.get("hold"):
        out.append(" neighbor %s timers %s %s" % (name, t.get("keepalive", "3"), t.get("hold", "9")))
    if t.get("connection-retry"):
        out.append(" neighbor %s timers connect %s" % (name, t["connection-retry"]))
    if t.get("route-advertisement"):
        out.append(" neighbor %s advertisement-interval %s" % (name, t["route-advertisement"]))
    bfd = n.get("bfd", {})
    if bfd.get("enable") == "on":
        if bfd.get("detect-multiplier") or bfd.get("min-rx") or bfd.get("min-tx"):
            out.append(" neighbor %s bfd %s %s %s" % (name, bfd.get("detect-multiplier", "3"),
                                                     bfd.get("min-rx", "300"), bfd.get("min-tx", "300")))
        else:
            out.append(" neighbor %s bfd" % name)
    return [l for l in out if l]


def _af_unicast(af: Dict[str, Any], default_paths: bool = True) -> List[str]:
    out: List[str] = []
    for pfx in sorted(af.get("network", {})):
        out.append("  network %s" % pfx)
    for proto, text in (("connected", "connected"), ("static", "static"), ("kernel", "kernel")):
        r = af.get("redistribute", {}).get(proto)
        if isinstance(r, dict) and r.get("enable", "on") == "on":
            line = "  redistribute %s" % text
            if r.get("metric"):
                line += " metric %s" % r["metric"]
            if r.get("route-map"):
                line += " route-map %s" % r["route-map"]
            out.append(line)
    mp = af.get("multipaths", {})
    out.append("  maximum-paths %s" % mp.get("ebgp", "64"))
    out.append("  maximum-paths ibgp %s" % mp.get("ibgp", "64"))
    for pfx, a in sorted(af.get("aggregate-route", {}).items()):
        out.append("  aggregate-address %s%s" % (pfx, " summary-only" if a.get("summary-only") == "on" else ""))
    return out


def build_frr(cfg: Dict[str, Any], hostname: str) -> str:
    L: List[str] = ["frr defaults datacenter", "hostname %s" % hostname,
                    "log file /var/log/frr/frr.log informational", "service integrated-vtysh-config", "!"]
    vrfs = cfg.get("vrf", {})
    for vrf in sorted(vrfs, key=natural_key):
        if vrf in ("default", "mgmt"):
            continue
        for vni in sorted(vrfs[vrf].get("evpn", {}).get("vni", {}), key=int):
            L += ["vrf %s" % vrf, " vni %s" % vni, "exit-vrf", "!"]

    evpn_on = cfg.get("evpn", {}).get("enable") == "on"
    for vrf in ["default"] + sorted((v for v in vrfs if v not in ("default", "mgmt")), key=natural_key):
        v = vrfs.get(vrf, {})
        bgp = v.get("router", {}).get("bgp", {})
        asn = _asn(cfg, vrf)
        l3vni = bool(v.get("evpn", {}).get("vni"))
        if not asn or bgp.get("enable") == "off":
            continue
        if vrf != "default" and not bgp and not l3vni:
            continue
        if vrf == "default" and not bgp and not evpn_on:
            continue
        L.append("router bgp %s%s" % (asn, "" if vrf == "default" else " vrf %s" % vrf))
        rid = _router_id(cfg, vrf)
        if rid:
            L.append(" bgp router-id %s" % rid)
        L.append(" no bgp ebgp-requires-policy")
        multipath_off = (bgp.get("path-selection", {}).get("multipath", {}).get("aspath-ignore")
                         or cfg.get("router", {}).get("bgp", {}).get("path-selection", {})
                         .get("multipath", {}).get("aspath-ignore")) == "off"
        if not multipath_off:
            L.append(" bgp bestpath as-path multipath-relax")
        timers = bgp.get("timers", {})
        if timers.get("keepalive") or timers.get("hold"):
            L.append(" timers bgp %s %s" % (timers.get("keepalive", "3"), timers.get("hold", "9")))
        groups = bgp.get("peer-group", {})
        for name in sorted(groups, key=natural_key):
            L += _peer_lines(name, groups[name], True, groups)
        nbrs = bgp.get("neighbor", {})
        for name in sorted(nbrs, key=natural_key):
            L += _peer_lines(name, nbrs[name], False, groups)
        L.append(" !")
        af4 = bgp.get("address-family", {}).get("ipv4-unicast", {})
        L.append(" address-family ipv4 unicast")
        L += _af_unicast(af4)
        for name in sorted(nbrs, key=natural_key):
            if nbrs[name].get("address-family", {}).get("ipv4-unicast", {}).get("enable") == "off":
                L.append("  no neighbor %s activate" % name)
            if nbrs[name].get("address-family", {}).get("ipv4-unicast", {}).get("route-reflector-client") == "on":
                L.append("  neighbor %s route-reflector-client" % name)
        L.append(" exit-address-family")
        L.append(" !")
        evpn_af = bgp.get("address-family", {}).get("l2vpn-evpn", {}).get("enable") == "on"
        export = af4.get("route-export", {}).get("to-evpn", {}).get("enable", "on")
        want_evpn = (vrf == "default" and (evpn_af or evpn_on)) or (vrf != "default" and l3vni)
        if want_evpn:
            L.append(" address-family l2vpn evpn")
            if vrf == "default":
                for name in sorted(groups, key=natural_key):
                    if groups[name].get("address-family", {}).get("l2vpn-evpn", {}).get("enable") == "on":
                        L.append("  neighbor %s activate" % name)
                for name in sorted(nbrs, key=natural_key):
                    if nbrs[name].get("address-family", {}).get("l2vpn-evpn", {}).get("enable") == "on":
                        L.append("  neighbor %s activate" % name)
                if evpn_on:
                    L.append("  advertise-all-vni")
                    if cfg.get("evpn", {}).get("route-advertise", {}).get("svi-ip") == "on":
                        L.append("  advertise-svi-ip")
            elif export == "on":
                L.append("  advertise ipv4 unicast")
            L.append(" exit-address-family")
        L.append("exit")
        L.append("!")
    return "\n".join(L) + "\n"
