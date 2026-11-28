"""Semantic checks run before anything touches the kernel.

Returns (errors, warnings).  Errors abort `nv config apply`; warnings are printed and the
unsupported part is ignored (so a course config that includes MLAG still loads everything else).
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .idlist import natural_key

BRIDGE = "br_default"
NO_VRF_HELP = (
    "this node's kernel cannot create VRF devices (Docker Desktop's kernel has no CONFIG_NET_VRF). "
    "VRF / L3VNI labs need a runtime with a full Linux kernel - see docs/runtime.md"
)


def vrf_names(cfg: Dict[str, Any]) -> List[str]:
    """Every non-default VRF mentioned anywhere in the config."""
    names = set(n for n in cfg.get("vrf", {}) if n not in ("default", "mgmt"))
    for entry in cfg.get("interface", {}).values():
        vrf = entry.get("ip", {}).get("vrf")
        if isinstance(vrf, str) and vrf not in ("default", "mgmt"):
            names.add(vrf)
    return sorted(names)


def _asn(cfg: Dict[str, Any], vrf: str) -> str:
    bgp = cfg.get("vrf", {}).get(vrf, {}).get("router", {}).get("bgp", {})
    return bgp.get("autonomous-system") or cfg.get("router", {}).get("bgp", {}).get("autonomous-system", "")


def validate(cfg: Dict[str, Any], facts: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    ifaces: Dict[str, Any] = cfg.get("interface", {})
    existing_swps = set(facts.get("swps", []))
    check_swps = bool(existing_swps)

    for dom in cfg.get("bridge", {}).get("domain", {}):
        if dom != BRIDGE:
            errors.append("bridge domain '%s': nv-lite supports only the VLAN-aware bridge '%s'" % (dom, BRIDGE))

    bond_of: Dict[str, str] = {}
    for name, e in sorted(ifaces.items()):
        etype = e.get("type")
        if not etype:
            errors.append("interface '%s': cannot infer its type from the name; run "
                          "'nv set interface %s type <swp|bond|svi>'" % (name, name))
            continue
        if etype == "swp" and check_swps and name not in existing_swps:
            errors.append("interface '%s' does not exist on this node (available: %s)"
                          % (name, ", ".join(sorted(existing_swps, key=natural_key)) or "none"))
        link = e.get("link", {})
        for attr in ("speed", "breakout", "auto-negotiate", "duplex", "fec"):
            if attr in link:
                warnings.append("interface %s: 'link %s' is accepted but has no effect on a container (veth) link"
                                % (name, attr))
        for dom in e.get("bridge", {}).get("domain", {}):
            if dom != BRIDGE:
                errors.append("interface '%s': bridge domain '%s' is not supported (only %s)" % (name, dom, BRIDGE))
        bridged = BRIDGE in e.get("bridge", {}).get("domain", {})
        if bridged and e.get("ip", {}).get("address"):
            errors.append("interface '%s' is a bridge port and cannot also have an IP address" % name)
        if etype == "bond":
            members = list(e.get("bond", {}).get("member", {}))
            if not members:
                errors.append("bond '%s' has no members ('nv set interface %s bond member swp1-2')" % (name, name))
            for m in members:
                if m in bond_of:
                    errors.append("interface '%s' is a member of two bonds (%s, %s)" % (m, bond_of[m], name))
                bond_of[m] = name
                if check_swps and m not in existing_swps:
                    errors.append("bond '%s': member '%s' does not exist on this node" % (name, m))
                me = ifaces.get(m, {})
                if me.get("ip", {}).get("address") or BRIDGE in me.get("bridge", {}).get("domain", {}):
                    errors.append("interface '%s' is a bond member: configure IP/bridge on the bond" % m)
            if "mlag" in e.get("bond", {}):
                warnings.append("bond %s: 'mlag' is not emulated (no clagd); created as a plain LACP bond" % name)
        if etype == "peerlink":
            warnings.append("interface peerlink: MLAG is not emulated; 'peerlink' is ignored")
        if etype == "svi" and not e.get("vlan"):
            errors.append("SVI '%s' has no vlan ('nv set interface %s vlan <id>')" % (name, name))
        if etype == "eth" and e.get("ip", {}).get("address"):
            warnings.append("interface eth0 is the management port managed by containerlab; left unchanged")

    if cfg.get("mlag"):
        warnings.append("'nv set mlag ...' is not emulated (needs Cumulus clagd + ASIC); ignored")

    vrfs = vrf_names(cfg)
    if vrfs and not facts.get("vrf_supported", True):
        errors.append("VRF %s: %s" % (", ".join(vrfs), NO_VRF_HELP))
    for name, e in ifaces.items():
        vrf = e.get("ip", {}).get("vrf")
        if vrf and vrf not in ("default", "mgmt") and vrf not in cfg.get("vrf", {}):
            warnings.append("interface %s uses vrf '%s' which is not declared ('nv set vrf %s'); creating it"
                            % (name, vrf, vrf))

    vlan_map = cfg.get("bridge", {}).get("domain", {}).get(BRIDGE, {}).get("vlan", {})
    has_vni = any(isinstance(v, dict) and v.get("vni") for v in vlan_map.values())
    l3vnis = [(vrf, vni) for vrf, v in cfg.get("vrf", {}).items() for vni in v.get("evpn", {}).get("vni", {})]
    vxlan = cfg.get("nve", {}).get("vxlan", {})
    if (has_vni or l3vnis) and vxlan.get("enable", "on") == "on":
        if not vxlan.get("source", {}).get("address"):
            errors.append("VNIs are configured but 'nve vxlan source address' is not set")
    if has_vni and cfg.get("bridge", {}).get("domain", {}).get(BRIDGE, {}).get("stp"):
        warnings.append("bridge br_default has VNIs: kernel STP is disabled on it (it would block the VXLAN ports)")
    seen: Dict[str, str] = {}
    for vlan, v in vlan_map.items():
        for vni in (v.get("vni", {}) if isinstance(v, dict) else {}):
            if vni in seen:
                errors.append("VNI %s is mapped to both VLAN %s and VLAN %s" % (vni, seen[vni], vlan))
            seen[vni] = vlan
    for vrf, vni in l3vnis:
        if vni in seen:
            errors.append("L3 VNI %s of vrf %s is already used as an L2 VNI" % (vni, vrf))
    if cfg.get("evpn", {}).get("enable") == "on":
        af = cfg.get("vrf", {}).get("default", {}).get("router", {}).get("bgp", {}).get("address-family", {})
        if af.get("l2vpn-evpn", {}).get("enable") != "on":
            warnings.append("evpn is enabled but 'vrf default router bgp address-family l2vpn-evpn enable on' is not set")

    for vrf, v in cfg.get("vrf", {}).items():
        bgp = v.get("router", {}).get("bgp", {})
        if not bgp:
            continue
        if bgp.get("neighbor") and not _asn(cfg, vrf):
            errors.append("vrf %s: BGP neighbors exist but 'nv set router bgp autonomous-system' is missing" % vrf)
        for nbr, n in bgp.get("neighbor", {}).items():
            if not n.get("remote-as") and not n.get("peer-group"):
                errors.append("vrf %s neighbor %s: 'remote-as' is required" % (vrf, nbr))
            pg = n.get("peer-group")
            if pg and pg not in bgp.get("peer-group", {}):
                errors.append("vrf %s neighbor %s: peer-group '%s' is not defined" % (vrf, nbr, pg))
    return errors, warnings
