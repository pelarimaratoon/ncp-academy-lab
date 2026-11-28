#!/usr/bin/env python3
"""Measurements for the AI-infrastructure use cases (stdlib only, talks to Docker).

usage: python3 validation/usecases.py <command>
  uc1-failover        ping across the rail fabric, fail the active uplink, report outage
  uc3-ecmp            same 16-flow transfer with L3 hashing, then L4 hashing: link balance
  uc4-balance         how many destinations each leaf01 uplink carries (IB LFT)
  uc4-break           fail leaf01<->spine01, re-sweep, show the new path
  uc4-restore         restore the link
"""
import os
import re
import subprocess
import sys
import time

os.environ["PATH"] = os.path.expanduser("~/.docker/bin") + os.pathsep + os.environ.get("PATH", "")


def dx(container, cmd, timeout=120):
    p = subprocess.run(["docker", "exec", container, "sh", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    return (p.stdout + p.stderr).strip()


def counter(container, port, stat="tx_packets"):
    return int(dx(container, "cat /sys/class/net/%s/statistics/%s" % (port, stat)) or 0)


# ------------------------------------------------------------------ UC1
def uc1_failover(interval=0.05, count=400):
    pfx = "clab-ncp-uc1-"
    dst = "10.2.2.1"   # gpu2's rail-2 NIC: reachable from gpu1 rail 1 only through leaf1 -> spine -> leaf2
    ping = subprocess.Popen(["docker", "exec", pfx + "gpu1", "ping", "-i", str(interval), "-c", str(count), "-I", "10.1.1.1", dst],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(1)
    a0 = {p: counter(pfx + "leaf1", p) for p in ("swp9", "swp10")}
    time.sleep(1.5)
    a1 = {p: counter(pfx + "leaf1", p) for p in ("swp9", "swp10")}
    active = max(a1, key=lambda p: a1[p] - a0[p])
    dx(pfx + "leaf1", "ip link set %s down" % active)
    t_fail = time.time()
    out, _ = ping.communicate(timeout=count * interval + 60)
    dx(pfx + "leaf1", "ip link set %s up" % active)
    m = re.search(r"(\d+) packets transmitted, (\d+) received", out)
    sent, got = (int(m.group(1)), int(m.group(2))) if m else (count, 0)
    return {"active_uplink": active, "sent": sent, "lost": sent - got, "outage_ms": round((sent - got) * interval * 1000), "t": round(time.time() - t_fail, 1)}


# ------------------------------------------------------------------ UC3
def uc3_ecmp(policy, flows=16, secs=4):
    """policy 0 = hash on L3 (src/dst IP); 1 = hash on L4 5-tuple (what the labs configure)."""
    lab = "clab-ncp-bootcamp-"
    if policy is not None:
        dx(lab + "leaf1", "sysctl -w net.ipv4.fib_multipath_hash_policy=%d" % policy)
    dx(lab + "host3", "pkill iperf3; true")
    subprocess.Popen(["docker", "exec", lab + "host3", "iperf3", "-s"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    b0 = {p: counter(lab + "leaf1", p, "tx_bytes") for p in ("swp1", "swp2")}
    dx(lab + "host1", "iperf3 -c 172.16.28.2 -P %d -t %d >/dev/null 2>&1" % (flows, secs), timeout=secs + 40)
    b1 = {p: counter(lab + "leaf1", p, "tx_bytes") for p in ("swp1", "swp2")}
    dx(lab + "host3", "pkill iperf3; true")
    delta = {p: b1[p] - b0[p] for p in b0}
    total = sum(delta.values()) or 1
    return {p: (v, round(100.0 * v / total, 1)) for p, v in delta.items()}


# ------------------------------------------------------------------ UC4
def ibx(cmd, node="dgx01 mlx5_0"):
    p = subprocess.run(["docker", "exec", "ncp-ibsim", "ibhost", node, "sh", "-c", cmd], capture_output=True, text=True, timeout=60)
    return (p.stdout + p.stderr).strip()


def uc4_balance(lid=2):
    counts = {}
    for line in ibx("ibroute %d" % lid).splitlines():
        m = re.match(r"0x[0-9a-f]+ (\d+) :", line)
        if m:
            counts[int(m.group(1))] = counts.get(int(m.group(1)), 0) + 1
    return counts


def ib_sweep():
    subprocess.run(["docker", "exec", "ncp-ibsim", "pkill", "-HUP", "opensm"], capture_output=True)
    time.sleep(6)


def uc4_break():
    subprocess.run(["docker", "exec", "ncp-ibsim", "ibsim-cmd", "Unlink", '"leaf01"[21]'], capture_output=True)
    ib_sweep()


def uc4_restore():
    subprocess.run(["docker", "exec", "ncp-ibsim", "ibsim-cmd", "ReLink", '"leaf01"[21]'], capture_output=True)
    ib_sweep()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "uc1-failover":
        r = uc1_failover()
        print("active uplink on leaf1: %(active_uplink)s | sent %(sent)d, lost %(lost)d -> outage ~%(outage_ms)d ms" % r)
    elif cmd == "uc3-ecmp":
        for policy, label in ((0, "L3 hash (src/dst IP only)"), (1, "L4 hash (5-tuple)")):
            r = uc3_ecmp(policy)
            print("%-26s " % label + "  ".join("%s: %5.1f%% (%d MB)" % (p, pct, v // 1000000) for p, (v, pct) in sorted(r.items())))
    elif cmd == "uc3-measure":
        r = uc3_ecmp(None)
        print("current hash policy  " + "  ".join("%s: %5.1f%%" % (p, pct) for p, (v, pct) in sorted(r.items())))
    elif cmd == "uc4-balance":
        print("leaf01 LFT: destinations per exit port ->", uc4_balance())
    elif cmd == "uc4-break":
        uc4_break()
        print(ibx("ibtracert 5 8"))
        print("leaf01 LFT:", uc4_balance())
    elif cmd == "uc4-restore":
        uc4_restore()
        print("leaf01 LFT:", uc4_balance())
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
