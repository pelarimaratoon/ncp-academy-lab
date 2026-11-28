"""Grammar of the NVUE subset understood by nv-lite, and the parser for `nv set/unset`.

The grammar is a tree of ``Node`` objects:

* ``kw``     literal keywords that may follow (``link``, ``mtu`` ...)
* ``idspec`` a variable segment, e.g. an interface name or a VLAN list (``(idtype, child)``)
* ``leaf``   the node consumes one value token (type name such as ``onoff`` or ``int:552-9216``)

Anything outside this grammar is rejected with a message listing what *is* valid at that point,
so a typo never silently configures nothing.
"""
from __future__ import annotations

import ipaddress
import re
from typing import Dict, List, Optional, Sequence, Tuple

from . import idlist


class SchemaError(Exception):
    """A command is outside the nv-lite grammar or has an invalid value."""


Assignment = Tuple[Tuple[str, ...], Optional[str]]


class Node:
    __slots__ = ("kw", "idspec", "leaf")

    def __init__(self, kw: Optional[Dict[str, "Node"]] = None,
                 idspec: Optional[Tuple[str, "Node"]] = None,
                 leaf: Optional[str] = None) -> None:
        self.kw = kw or {}
        self.idspec = idspec
        self.leaf = leaf


def N(kw: Optional[Dict[str, Node]] = None) -> Node:
    return Node(kw=kw)


def L(vtype: str) -> Node:
    return Node(leaf=vtype)


def I(idtype: str, child: Optional[Node] = None) -> Node:  # noqa: E743
    return Node(idspec=(idtype, child if child is not None else Node()))


# --------------------------------------------------------------------------- grammar
def _build() -> Node:
    onoff = "onoff"

    bridge_port = N({
        "access": L("vlan"),
        "vlan": I("vlans"),
        "untagged": L("vlan_or_none"),
        "learning": L("enum:on,off"),
        "stp": N({
            "admin-edge": L(onoff), "auto-edge": L(onoff), "bpdu-guard": L(onoff),
            "bpdu-filter": L(onoff), "network": L(onoff), "restrrole": L(onoff),
            "restrtcn": L(onoff), "path-cost": L("int"), "priority": L("int"),
        }),
    })

    iface = N({
        "type": L("enum:swp,bond,svi,loopback,eth,sub,peerlink"),
        "description": L("str"),
        "qos": N({"shaper": N({"rate": L("int:1-100000")})}),
        "link": N({
            "state": L("enum:up,down"), "mtu": L("int:552-9216"), "speed": L("str"),
            "breakout": L("str"), "auto-negotiate": L(onoff), "duplex": L("str"), "fec": L("str"),
        }),
        "ip": N({
            "address": I("pfx_or_dhcp"),
            "gateway": I("ip"),
            "vrf": L("name"),
            "vrr": N({
                "enable": L(onoff), "address": I("pfx"), "mac-address": L("mac"),
                "mac-id": L("int"), "state": L("enum:up,down"),
            }),
        }),
        "vlan": L("vlan"),
        "bond": N({
            "member": I("ifnames"),
            "mode": L("enum:lacp,static"),
            "lacp-rate": L("enum:fast,slow"),
            "lacp-bypass": L(onoff),
            "mlag": N({"id": L("int"), "enable": L(onoff)}),
        }),
        "bridge": N({"domain": I("name", bridge_port)}),
    })

    bridge_vlan = N({
        "vni": I("vnis", N({
            "flooding": N({
                "head-end-replication": I("ip_or_evpn"),
                "enable": L("enum:on,off,auto"),
            }),
        })),
    })

    bgp_af_unicast = N({
        "enable": L(onoff),
        "network": I("pfx"),
        "redistribute": N({
            "connected": N({"enable": L(onoff), "route-map": L("name"), "metric": L("int")}),
            "static": N({"enable": L(onoff), "route-map": L("name"), "metric": L("int")}),
            "kernel": N({"enable": L(onoff)}),
        }),
        "multipaths": N({"ebgp": L("int"), "ibgp": L("int")}),
        "route-export": N({"to-evpn": N({"enable": L(onoff)})}),
        "aggregate-route": I("pfx", N({"summary-only": L(onoff)})),
    })
    bgp_af_evpn = N({"enable": L(onoff)})

    def bgp_peer(with_type: bool) -> Node:
        kw = {
            "remote-as": L("asn_or_kw"),
            "description": L("str"),
            "enable": L(onoff),
            "passive-mode": L(onoff),
            "update-source": L("str"),
            "password": L("str"),
            "bfd": N({"enable": L(onoff), "detect-multiplier": L("int"),
                      "min-rx": L("int"), "min-tx": L("int")}),
            "timers": N({"keepalive": L("int"), "hold": L("int"),
                         "connection-retry": L("int"), "route-advertisement": L("int")}),
            "address-family": N({
                "ipv4-unicast": N({"enable": L(onoff), "route-reflector-client": L(onoff)}),
                "ipv6-unicast": N({"enable": L(onoff)}),
                "l2vpn-evpn": N({"enable": L(onoff)}),
            }),
        }
        if with_type:
            kw["type"] = L("enum:numbered,unnumbered")
            kw["peer-group"] = L("name")
        return N(kw)

    vrf_bgp = N({
        "enable": L(onoff),
        "router-id": L("ip"),
        "autonomous-system": L("asn"),
        "neighbor": I("nbr", bgp_peer(True)),
        "peer-group": I("name", bgp_peer(False)),
        "address-family": N({
            "ipv4-unicast": bgp_af_unicast,
            "ipv6-unicast": bgp_af_unicast,
            "l2vpn-evpn": bgp_af_evpn,
        }),
        "path-selection": N({"multipath": N({"aspath-ignore": L(onoff)})}),
        "timers": N({"keepalive": L("int"), "hold": L("int")}),
    })

    root = N({
        "system": N({
            "hostname": L("str"), "timezone": L("str"),
            "global": N({"anycast-mac": L("mac"), "fabric-mac": L("mac"),
                         "fabric-id": L("int"), "system-mac": L("mac")}),
        }),
        "interface": I("ifnames", iface),
        "qos": N({
            "roce": N({"enable": L(onoff), "mode": L("enum:lossless,lossy")}),
            "pfc": N({"enable": L(onoff), "switch-priority": L("str")}),
            "congestion-control": N({"ecn": L(onoff), "min-threshold": L("int:1000-100000000"),
                                     "max-threshold": L("int:1000-100000000"), "probability": L("int:1-100")}),
        }),
        "bridge": N({"domain": I("name", N({
            "type": L("enum:vlan-aware"),
            "vlan": I("vlans", bridge_vlan),
            "untagged": L("vlan_or_none"),
            "mac-address": L("mac"),
            "stp": N({"priority": L("int"), "state": L("enum:up,down"),
                      "forward-delay": L("int"), "hello-time": L("int"), "max-age": L("int")}),
        }))}),
        "mlag": N({
            "enable": L(onoff), "mac-address": L("mac"), "peer-ip": L("str"),
            "priority": L("int"), "init-delay": L("int"),
            "backup": I("ip", N({"vrf": L("name")})),
        }),
        "nve": N({"vxlan": N({
            "enable": L(onoff),
            "source": N({"address": L("ip")}),
            "mac-learning": L(onoff),
            "arp-nd-suppress": L(onoff),
            "mtu": L("int"),
            "port": L("int"),
            "flooding": N({"enable": L("enum:on,off,auto"), "head-end-replication": I("ip_or_evpn")}),
            "mlag": N({"shared-address": L("ip")}),
        })}),
        "evpn": N({
            "enable": L(onoff),
            "route-advertise": N({"svi-ip": L(onoff), "default-gateway": L(onoff)}),
        }),
        "vrf": I("name", N({
            "table": L("str"),
            "evpn": N({"enable": L(onoff), "vni": I("vnis", N({"prefix-routes-only": L(onoff)}))}),
            "router": N({"bgp": vrf_bgp}),
        })),
        "router": N({
            "bgp": N({
                "enable": L(onoff), "autonomous-system": L("asn"), "router-id": L("ip"),
                "graceful-restart": N({"mode": L("enum:full,helper-only,off"), "restart-time": L("int")}),
                "policy-update-timer": L("int"),
                "wait-for-install": L(onoff),
                "path-selection": N({"multipath": N({"aspath-ignore": L(onoff)})}),
            }),
            "vrr": N({"enable": L(onoff)}),
        }),
    })
    return root


GRAMMAR = _build()

# --------------------------------------------------------------------------- validators
_MAC = re.compile(r"^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$")
_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.:-]*$")
_IFNAME = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,14}$")


def describe(vtype: str) -> str:
    if vtype.startswith("enum:"):
        return "|".join(vtype[5:].split(","))
    if vtype.startswith("int:"):
        return "integer %s" % vtype[4:]
    return {
        "str": "text", "int": "integer", "onoff": "on|off", "mac": "mac-address",
        "ip": "ip-address", "pfx": "ip/prefix", "vlan": "vlan-id (1-4094)",
        "vlan_or_none": "vlan-id|none", "asn": "asn", "asn_or_kw": "external|internal|asn",
        "name": "name",
    }.get(vtype, vtype)


def describe_id(idtype: str) -> str:
    return {
        "ifnames": "interface-name(s)", "vlans": "vlan-id(s)", "vnis": "vni(s)", "name": "name",
        "ip": "ip-address", "pfx": "ip/prefix", "pfx_or_dhcp": "ip/prefix|dhcp",
        "nbr": "swpN|ip-address", "ip_or_evpn": "ip-address|evpn",
    }.get(idtype, idtype)


def validate_value(vtype: str, tok: str) -> str:
    try:
        if vtype == "str":
            if not tok:
                raise ValueError("empty")
            return tok
        if vtype == "int":
            if not tok.isdigit():
                raise ValueError("not an integer")
            return str(int(tok))
        if vtype.startswith("int:"):
            lo, hi = (int(x) for x in vtype[4:].split("-"))
            if not tok.isdigit() or not lo <= int(tok) <= hi:
                raise ValueError("must be an integer in %d-%d" % (lo, hi))
            return str(int(tok))
        if vtype == "onoff":
            if tok not in ("on", "off"):
                raise ValueError("must be on or off")
            return tok
        if vtype.startswith("enum:"):
            choices = vtype[5:].split(",")
            if tok not in choices:
                raise ValueError("must be one of: %s" % ", ".join(choices))
            return tok
        if vtype == "mac":
            if not _MAC.match(tok):
                raise ValueError("expected a MAC address like 00:00:5e:00:01:01")
            return tok
        if vtype == "ip":
            ipaddress.ip_address(tok)
            return tok
        if vtype == "pfx":
            if "/" not in tok:
                raise ValueError("expected address/prefix-length")
            ipaddress.ip_interface(tok)
            return tok
        if vtype == "vlan":
            if not tok.isdigit() or not 1 <= int(tok) <= 4094:
                raise ValueError("VLAN id must be 1-4094")
            return str(int(tok))
        if vtype == "vlan_or_none":
            if tok == "none":
                return tok
            return validate_value("vlan", tok)
        if vtype == "asn":
            if not tok.isdigit() or not 1 <= int(tok) <= 4294967295:
                raise ValueError("AS number must be 1-4294967295")
            return str(int(tok))
        if vtype == "asn_or_kw":
            if tok in ("external", "internal"):
                return tok
            return validate_value("asn", tok)
        if vtype == "name":
            if not _NAME.match(tok):
                raise ValueError("invalid name")
            return tok
    except ValueError as exc:
        raise SchemaError("invalid value %r: %s" % (tok, exc))
    raise SchemaError("internal error: unknown value type %r" % vtype)


def parse_id(idtype: str, tok: str) -> List[str]:
    """Parse a variable path segment; list-capable types expand to several keys."""
    try:
        if idtype == "ifnames":
            names = idlist.expand(tok)
            for n in names:
                if not _IFNAME.match(n):
                    raise ValueError("invalid interface name %r" % n)
            return names
        if idtype == "vlans":
            return [validate_value("vlan", v) for v in idlist.expand(tok)]
        if idtype == "vnis":
            out = []
            for v in idlist.expand(tok):
                if not v.isdigit() or not 1 <= int(v) <= 16777215:
                    raise ValueError("VNI must be 1-16777215")
                out.append(str(int(v)))
            return out
        if idtype == "name":
            return [validate_value("name", tok)]
        if idtype == "ip":
            return [validate_value("ip", tok)]
        if idtype == "pfx":
            return [validate_value("pfx", tok)]
        if idtype == "pfx_or_dhcp":
            return [tok] if tok in ("dhcp", "dhcp6") else [validate_value("pfx", tok)]
        if idtype == "nbr":
            try:
                ipaddress.ip_address(tok)
                return [tok]
            except ValueError:
                if not _IFNAME.match(tok):
                    raise ValueError("neighbor must be an interface (swp1) or an IP address")
                return [tok]
        if idtype == "ip_or_evpn":
            return [tok] if tok == "evpn" else [validate_value("ip", tok)]
    except (ValueError, SchemaError) as exc:
        raise SchemaError("invalid %s %r: %s" % (describe_id(idtype), tok, exc))
    raise SchemaError("internal error: unknown id type %r" % idtype)


# --------------------------------------------------------------------------- parsing
def valid_next(node: Node) -> List[str]:
    items = sorted(node.kw)
    if node.idspec:
        items.append("<%s>" % describe_id(node.idspec[0]))
    if node.leaf:
        items.append("<%s>" % describe(node.leaf))
    return items


def _walk(node: Node, toks: Sequence[str], path: List[str], op: str, out: List[Assignment]) -> None:
    if not toks:
        if node.leaf is not None and op == "set":
            raise SchemaError("missing value after '%s' (expected %s)" % (" ".join(path[-1:]), describe(node.leaf)))
        out.append((tuple(path), None))
        return
    tok = toks[0]
    if node.leaf is not None:
        if len(toks) > 1:
            raise SchemaError("unexpected extra arguments: %s" % " ".join(toks[1:]))
        if op == "unset":
            raise SchemaError("'nv unset' takes no value (got %r)" % tok)
        out.append((tuple(path), validate_value(node.leaf, tok)))
        return
    if tok in node.kw:
        _walk(node.kw[tok], toks[1:], path + [tok], op, out)
        return
    if node.idspec is not None:
        idtype, child = node.idspec
        for key in parse_id(idtype, tok):
            _walk(child, toks[1:], path + [key], op, out)
        return
    raise SchemaError("%r is not valid here. Valid: %s" % (tok, ", ".join(valid_next(node)) or "(nothing)"))


def parse(tokens: Sequence[str], op: str) -> List[Assignment]:
    """Parse the tokens after `nv set` / `nv unset` into (path, value) assignments."""
    if op not in ("set", "unset"):
        raise ValueError(op)
    if not tokens:
        raise SchemaError("incomplete command. Valid: %s" % ", ".join(valid_next(GRAMMAR)))
    out: List[Assignment] = []
    _walk(GRAMMAR, list(tokens), [], op, out)
    return out


def complete(tokens: Sequence[str]) -> List[str]:
    """What may follow these tokens? (used for `nv set ... -h`)"""
    node = GRAMMAR
    for tok in tokens:
        if node.leaf is not None:
            return []
        if tok in node.kw:
            node = node.kw[tok]
        elif node.idspec is not None:
            node = node.idspec[1]
        else:
            return valid_next(node)
    return valid_next(node)


def path_kinds(path: Sequence[str]) -> List[str]:
    """Classify each path element as 'kw' (keyword), 'id' (variable) or 'leaf'."""
    kinds: List[str] = []
    node = GRAMMAR
    for elem in path:
        if node.leaf is not None:
            kinds.append("leaf")
            continue
        if elem in node.kw:
            kinds.append("kw")
            node = node.kw[elem]
        elif node.idspec is not None:
            kinds.append("id")
            node = node.idspec[1]
        else:
            kinds.append("kw")
    return kinds


SWP_RE = re.compile(r"^swp\d+(s\d+)?$")
VLAN_IF_RE = re.compile(r"^vlan(\d+)$")


def infer_interface_type(name: str) -> Optional[str]:
    """NVUE infers the interface type from its name."""
    if name == "lo":
        return "loopback"
    if name == "eth0":
        return "eth"
    if SWP_RE.match(name):
        return "swp"
    if VLAN_IF_RE.match(name):
        return "svi"
    if name == "peerlink":
        return "peerlink"
    return None
