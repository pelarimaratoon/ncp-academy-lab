"""`nv show ...` - nv-lite maps each supported show command to the Linux/FRR command that
produces the information, and says which one it ran (so you learn the underlying tool)."""
from __future__ import annotations

import subprocess
import sys
from typing import List, Optional, Sequence, Tuple

# (prefix tokens, command) - longest prefix wins.  "{1}" is replaced by the token after the prefix.
TABLE: List[Tuple[Tuple[str, ...], List[str]]] = [
    (("system",), ["sh", "-c", "hostname; uname -srm; uptime"]),
    (("interface",), ["ip", "-br", "addr", "show"]),
    (("bridge", "domain", "br_default", "mac-table"), ["bridge", "fdb", "show", "br", "br_default"]),
    (("bridge", "domain", "br_default", "vlan"), ["bridge", "vlan", "show"]),
    (("bridge", "domain", "br_default"), ["bridge", "-d", "link", "show", "master", "br_default"]),
    (("bridge",), ["bridge", "vlan", "show"]),
    (("vrf",), ["ip", "-br", "link", "show", "type", "vrf"]),
    (("router", "bgp"), ["vtysh", "-c", "show bgp summary"]),
    (("vrf", "default", "router", "bgp", "neighbor"), ["vtysh", "-c", "show bgp summary"]),
    (("vrf", "default", "router", "bgp"), ["vtysh", "-c", "show bgp summary"]),
    (("evpn", "vni"), ["vtysh", "-c", "show evpn vni"]),
    (("evpn", "mac"), ["vtysh", "-c", "show evpn mac vni all"]),
    (("evpn",), ["vtysh", "-c", "show evpn vni"]),
    (("nve", "vxlan"), ["ip", "-d", "link", "show", "type", "vxlan"]),
    (("qos",), ["sh", "-c", "echo 'PFC is not enforced (veth has no DCB). ECN/RED and shaper state per port:'; for p in $(ls /sys/class/net | grep ^swp); do tc -s qdisc show dev $p | grep -E 'qdisc (red|htb)|marked' | sed \"s/^/$p: /\"; done"]),
    (("platform",), ["sh", "-c", "uname -a"]),
]


def run(tokens: Sequence[str]) -> int:
    toks = [t for t in tokens if t not in ("-o", "json", "auto", "yaml")]
    best: Optional[Tuple[Tuple[str, ...], List[str]]] = None
    for prefix, cmd in TABLE:
        if tuple(toks[:len(prefix)]) == prefix and (best is None or len(prefix) > len(best[0])):
            best = (prefix, cmd)
    if toks[:1] == ["interface"] and len(toks) >= 2:
        best = (("interface", toks[1]), ["ip", "-d", "addr", "show", "dev", toks[1]])
    if toks[:1] == ["mlag"]:
        print("nv-lite: MLAG is not emulated (needs Cumulus clagd). See docs/nv-lite.md")
        return 2
    if best is None:
        print("nv-lite: 'nv show %s' is not implemented. Implemented: %s" % (
            " ".join(toks), ", ".join(sorted({" ".join(p) for p, _ in TABLE}))))
        return 2
    print("# nv-lite shows the output of: %s" % " ".join(best[1][-1:] if best[1][0] == "sh" else best[1]))
    sys.stdout.flush()
    return subprocess.call(best[1])
