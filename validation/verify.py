#!/usr/bin/env python3
"""Check that a practice reached its expected state.  Stdlib only; talks to the nodes via `docker exec`.

usage: python3 validation/verify.py <practice>     e.g. 05, 04b, 06
Each check polls until it passes or times out (routing/STP need time to converge).
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usecases  # noqa: E402

LAB = os.environ.get("LAB", "ncp-bootcamp")
PFX = "clab-%s-" % LAB
os.environ["PATH"] = os.path.expanduser("~/.docker/bin") + os.pathsep + os.environ.get("PATH", "")
SWITCHES = ["leaf1", "leaf2", "spine3", "spine4"]
RESULTS = []


def ex(node, cmd, timeout=20):
    p = subprocess.run(["docker", "exec", PFX + node, "sh", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).strip()


def vty(node, cmd):
    return ex(node, "vtysh -c '%s'" % cmd)


def jvty(node, cmd):
    try:
        return json.loads(vty(node, cmd + " json"))
    except ValueError:
        return {}


def check(desc, fn, timeout=45, skip=None):
    if skip:
        RESULTS.append(("SKIP", desc, skip))
        return
    deadline = time.time() + timeout
    last = ""
    while True:
        try:
            ok, last = fn()
        except Exception as exc:  # noqa: BLE001
            ok, last = False, str(exc)[:120]
        if ok or time.time() > deadline:
            break
        time.sleep(3)
    RESULTS.append(("PASS" if ok else "FAIL", desc, "" if ok else last))


def ping(src, dst, count=2):
    out = ex(src, "ping -c %d -W 2 %s" % (count, dst))
    return (" 0% packet loss" in out, out.splitlines()[-2] if out else "no output")


def ports_up(node, ports):
    bad = [p for p in ports if "UP" not in ex(node, "ip -br link show %s" % p)]
    return (not bad, "down: %s" % ",".join(bad))


def bgp_established(node, expected):
    peers = {}
    for af in jvty(node, "show bgp summary").values():
        peers.update(af.get("peers", {}))
    est = [n for n, p in peers.items() if p.get("state") == "Established"]
    return (len(est) >= expected, "%d/%d peers established" % (len(est), expected))


def evpn_vnis(node, vnis, remote_min=1):
    data = jvty(node, "show evpn vni")
    missing = [v for v in vnis if str(v) not in data]
    if missing:
        return (False, "VNI missing: %s" % missing)
    weak = [v for v in vnis if data[str(v)].get("type") == "L2" and data[str(v)].get("numRemoteVteps", 0) < remote_min]
    return (not weak, "no remote VTEP yet for VNI %s" % weak)


# ------------------------------------------------------------------ practices
def p01():
    for n in SWITCHES:
        ports = ["swp1", "swp2", "swp3", "swp4"] if n.startswith("spine") else ["swp1", "swp2", "swp5", "swp6", "swp8", "swp9"]
        check("%s: all swp ports admin-up" % n, lambda n=n, ports=ports: ports_up(n, ports))


def p02():
    for node, dst in (("leaf1", "172.16.13.3"), ("leaf1", "172.16.14.4"), ("leaf2", "172.16.23.3"), ("leaf2", "172.16.24.4")):
        check("%s pings %s (routed p2p link)" % (node, dst), lambda node=node, dst=dst: ping(node, dst))
    check("leaf1 swp1 has MTU 9000", lambda: ("mtu 9000" in ex("leaf1", "ip link show swp1"), ex("leaf1", "ip link show swp1")[:60]))


def stp_and_vlan():
    check("spine3 is the STP root bridge",
          lambda: (ex("spine3", "cat /sys/class/net/br_default/bridge/root_id") == ex("spine3", "cat /sys/class/net/br_default/bridge/bridge_id"), "root id differs"), timeout=60)
    check("STP blocks at least one port (the loop is broken)",
          lambda: (any("state blocking" in ex(n, "bridge link show") for n in SWITCHES), "no blocking port found"), timeout=60)
    check("host1 <-> host3 (VLAN 2) across the fabric", lambda: ping("host1", "172.16.2.3"), timeout=60)
    check("host2 <-> host4 (VLAN 3) across the fabric", lambda: ping("host2", "172.16.3.4"), timeout=60)


def p03():
    check("leaf1 swp8 is an access port in VLAN 2", lambda: ("2 PVID Egress Untagged" in ex("leaf1", "bridge vlan show dev swp8"), ex("leaf1", "bridge vlan show dev swp8")))
    stp_and_vlan()


def p04():
    stp_and_vlan()
    check("host1's gateway 172.16.2.254 answers with the VRR MAC", lambda: (
        "00:00:5e:00:01:02" in (ex("host1", "ping -c1 -W2 172.16.2.254 >/dev/null; ip neigh show 172.16.2.254")), ex("host1", "ip neigh show 172.16.2.254")))
    check("host1 reaches host2 across VLANs (routed by the anycast gateway)", lambda: ping("host1", "172.16.3.2"))


def p04b():
    for n in ("leaf1", "leaf2"):
        check("%s: bond56 negotiated LACP with its partner" % n, lambda n=n: (
            "Partner Mac Address" in ex(n, "cat /proc/net/bonding/bond56") and "Partner Mac Address: 00:00:00:00:00:00" not in ex(n, "cat /proc/net/bonding/bond56"), "no partner yet"), timeout=40)
    check("host1 <-> host3 (VLAN 2) through the bond", lambda: ping("host1", "172.16.2.3"), timeout=60)


def p05():
    for n in ("leaf1", "leaf2"):
        check("%s: 2 BGP peers Established (unnumbered)" % n, lambda n=n: bgp_established(n, 2))
    for n in ("spine3", "spine4"):
        check("%s: 2 BGP peers Established" % n, lambda n=n: bgp_established(n, 2))
    check("leaf1 sees 172.16.28.0/24 over 2 equal-cost paths (ECMP)", lambda: (
        vty("leaf1", "show ip route 172.16.28.0/24").count(", via swp") >= 2, vty("leaf1", "show ip route 172.16.28.0/24")[-120:]))
    check("host1 -> host3 (other AS)", lambda: ping("host1", "172.16.28.2"))
    check("host2 -> host4 (other AS)", lambda: ping("host2", "172.16.29.2"))


def p06():
    p05_underlay()
    for n in ("leaf1", "leaf2"):
        check("%s: VNI 10 and 20 learned remote VTEPs via EVPN" % n, lambda n=n: evpn_vnis(n, [10, 20]))
    check("host1 <-> host3 (VNI 10: VLAN 10 on leaf1, VLAN 100 on leaf2)", lambda: ping("host1", "172.16.10.28"), timeout=60)
    check("host2 <-> host4 (VNI 20)", lambda: ping("host2", "172.16.20.29"), timeout=60)


def p05_underlay():
    for n in SWITCHES:
        check("%s: BGP peers Established" % n, lambda n=n: bgp_established(n, 2))


def p07():
    vrf = ex("leaf1", "ip link add nvprobe type vrf table 9 2>&1 && ip link del nvprobe && echo vrf-ok").endswith("vrf-ok")
    skip = None if vrf else "this container kernel has no VRF support (Docker Desktop). See docs/runtime.md"
    p05_underlay()
    check("leaf1: L3 VNI 4001 up in VRF NVIDIA", lambda: (str(4001) in json.dumps(jvty("leaf1", "show evpn vni")), "L3 VNI missing"), skip=skip)
    if not skip:  # EVPN learns a host's IP from its ARP: let the silent hosts speak first
        for h, gw in (("host4", "172.16.20.254"), ("host1", "172.16.10.254")):
            ex(h, "ping -c 1 -W 2 %s >/dev/null 2>&1" % gw)
    check("host1 -> host4 routed through the L3 VNI (symmetric)", lambda: ping("host1", "172.16.20.29"), skip=skip, timeout=60)


def ib():
    def ibx(cmd):
        p = subprocess.run(["docker", "exec", "ncp-ibsim", "ibhost", "dgx01 mlx5_0", "sh", "-c", cmd], capture_output=True, text=True, timeout=30)
        return (p.stdout + p.stderr).strip()
    check("OpenSM is the master SM (sminfo)", lambda: ("SMINFO_MASTER" in ibx("sminfo"), ibx("sminfo")[:80]))
    check("fabric has 6 switches (4 leaf + 2 spine)", lambda: (ibx("ibswitches | wc -l") == "6", ibx("ibswitches | wc -l")))
    check("fabric has 17 channel adapters (16 DGX HCAs + ufm01)", lambda: (ibx("ibhosts | wc -l") == "17", ibx("ibhosts | wc -l")))
    check("dgx01 mlx5_0 port is Active with LID 5", lambda: ("State: Active" in ibx("ibstat") and "Base lid: 5" in ibx("ibstat"), ibx("ibstat")[:60]))
    check("ibtracert crosses a spine between rails (LID 5 -> LID 8)", lambda: ("spine" in ibx("ibtracert 5 8"), ibx("ibtracert 5 8")[:80]))


def uc1():
    global PFX
    PFX = "clab-ncp-uc1-"
    for n in ("leaf1", "leaf2", "leaf3", "leaf4"):
        check("%s: 2 BGP uplink peers Established" % n, lambda n=n: bgp_established(n, 2), timeout=60)
    for n in ("spine1", "spine2"):
        check("%s: 4 BGP peers Established" % n, lambda n=n: bgp_established(n, 4), timeout=60)
    check("leaf1: BFD sessions to both spines are up", lambda: (vty("leaf1", "show bfd peers brief").count(" up") >= 2, vty("leaf1", "show bfd peers brief")[-100:]), timeout=60)
    check("rail-local: gpu1 NIC1 -> gpu2 NIC1 (one leaf hop)", lambda: (" 0% packet loss" in ex("gpu1", "ping -c 2 -W 2 -I 10.1.1.1 10.1.2.1"), "no reply"))
    check("cross-rail: gpu1 NIC1 -> gpu2 NIC2 (leaf-spine-leaf)", lambda: (" 0% packet loss" in ex("gpu1", "ping -c 2 -W 2 -I 10.1.1.1 10.2.2.1"), "no reply"))
    check("leaf1 reaches rail 2 over 2 equal-cost spines", lambda: (vty("leaf1", "show ip route 10.2.2.0/31").count(", via swp") >= 2, vty("leaf1", "show ip route 10.2.2.0/31")[-120:]))
    r = {}

    def fail():
        if not r:
            r.update(usecases.uc1_failover())
        return (r["outage_ms"] <= 2000, "outage %d ms (lost %d of %d packets) when %s failed" % (r["outage_ms"], r["lost"], r["sent"], r["active_uplink"]))
    check("uplink failure: BFD reroutes in <= 2 s (measured by ping)", fail, timeout=1)
    if r:
        RESULTS.append(("INFO", "measured outage", "%d ms, uplink %s, %d/%d packets lost" % (r["outage_ms"], r["active_uplink"], r["lost"], r["sent"])))


def uc2():
    p05_underlay()
    for n in ("leaf1", "leaf2"):
        check("%s: tenant VNIs 5100 and 5200 know a remote VTEP" % n, lambda n=n: evpn_vnis(n, [5100, 5200]))
    check("tenant A: host1 <-> host3 (192.168.1.11 <-> .13)", lambda: ping("host1", "192.168.1.13"), timeout=60)
    check("tenant B: host2 <-> host4 (192.168.1.12 <-> .14) - same subnet as tenant A", lambda: ping("host2", "192.168.1.14"), timeout=60)
    check("isolation: tenant A host1 cannot reach tenant B host4 (192.168.1.14)", lambda: ("100% packet loss" in ex("host1", "ping -c 2 -W 1 192.168.1.14"), "ping unexpectedly worked"))
    check("isolation: host1 cannot reach host2 on the same leaf (192.168.1.12)", lambda: ("100% packet loss" in ex("host1", "ping -c 2 -W 1 192.168.1.12"), "ping unexpectedly worked"))

    def mac_isolation():
        mac = ex("host3", "cat /sys/class/net/eth2/address")
        lines = ex("leaf1", "bridge fdb show br br_default").splitlines()
        in_a = any(mac in l and "vxlan5100" in l for l in lines)
        in_b = any(mac in l and "vxlan5200" in l for l in lines)
        return (in_a and not in_b, "host3 MAC %s: in VNI 5100=%s, in VNI 5200=%s" % (mac, in_a, in_b))
    check("leaf1 learned host3's MAC only inside tenant A's VNI 5100", mac_isolation)


def uc3():
    check("underlay routed (run: make solve P=05) - host1 reaches host3", lambda: ping("host1", "172.16.28.2"))
    res = {}

    def run_both():
        if not res:
            for pol in (0, 1):
                res[pol] = usecases.uc3_ecmp(pol)
        return True, ""
    check("measure 16 parallel flows under both hash policies", run_both, timeout=1)
    if res:
        share = lambda pol: sorted(pct for _, pct in res[pol].values())
        check("L3 hashing polarizes: one uplink carries >= 90%% of the bytes (%s)" % share(0), lambda: (share(0)[-1] >= 90, str(res[0])))
        check("L4 hashing balances: each uplink carries >= 10%% (%s)" % share(1), lambda: (share(1)[0] >= 10, str(res[1])))


def uc4():
    bal = usecases.uc4_balance()
    check("leaf01 spreads remote destinations over both uplinks (ports 21/22)", lambda: (bal.get(21, 0) >= 5 and bal.get(22, 0) >= 5, str(bal)))
    usecases.uc4_break()
    after = usecases.uc4_balance()
    check("after Unlink leaf01[21]: SM moves every remote destination to port 22", lambda: (after.get(21, 0) == 0 and after.get(22, 0) >= 15, str(after)))
    check("ibtracert LID 5 -> 8 now crosses spine02", lambda: ("spine02" in usecases.ibx("ibtracert 5 8"), usecases.ibx("ibtracert 5 8")[:100]))
    usecases.uc4_restore()
    back = usecases.uc4_balance()
    check("after ReLink: both uplinks carry traffic again", lambda: (back.get(21, 0) >= 5 and back.get(22, 0) >= 5, str(back)))
    subprocess.run(["docker", "exec", "ncp-ibsim", "ibsim-cmd", "PerformanceSet", '"leaf01"[1]', "PortCounters.SymbolErrorCounter=321"], capture_output=True)
    check("injected symbol errors are visible in perfquery (troubleshooting drill)", lambda: ("SymbolErrorCounter:..............321" in usecases.ibx("perfquery 2 1"), usecases.ibx("perfquery 2 1")[:90]))


PRACTICES = {"uc1": uc1, "uc2": uc2, "uc3": uc3, "uc4": uc4, "ib": ib, "01": p01, "02": p02, "03": p03, "04": p04, "04b": p04b, "05": p05, "06": p06, "07": p07}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PRACTICES:
        print("usage: verify.py <%s>" % "|".join(PRACTICES))
        return 2
    PRACTICES[sys.argv[1]]()
    width = max(len(r[1]) for r in RESULTS)
    for status, desc, detail in RESULTS:
        color = {"PASS": "32", "FAIL": "31", "SKIP": "33", "INFO": "36"}[status]
        print("  \033[%sm%-4s\033[0m %-*s %s" % (color, status, width, desc, ("- " + detail) if detail else ""))
    fails = sum(1 for r in RESULTS if r[0] == "FAIL")
    print("\n%d passed, %d failed, %d skipped" % (sum(1 for r in RESULTS if r[0] == "PASS"), fails, sum(1 for r in RESULTS if r[0] == "SKIP")))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
