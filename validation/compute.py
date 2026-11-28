#!/usr/bin/env python3
"""Helpers for the congestion-control (ECN, PFC, DCQCN) and compute (all-reduce) use cases.

  ecn-run     [--ecn 0|1] [--min B] [--max B] [--rate MBIT] [--keep]   real ECN on the bootcamp lab (tc RED + iperf3)
  pfc-sim     [--pfc 0|1] [--same-prio 0|1]                   MODEL of a lossless queue with PFC pause (no PFC on veth)
  dcqcn-sim   [--senders N] [--kmin K] [--kmax K]             MODEL of DCQCN rate control (no RoCE NIC on a laptop)
  allreduce   [--mb N] [--rate MBIT] [--down leaf1:swp1]      real ring all-reduce over TCP across host1..host4

The "real" ones generate traffic through the lab containers; the MODEL ones are small deterministic
simulations. Output is one line of key=value pairs so that the curriculum can check it with a regex.
"""
import argparse
import os
import random
import re
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = "clab-ncp-bootcamp-"


def dx(node, cmd, timeout=120):
    r = subprocess.run(["docker", "exec", B + node, "sh", "-c", cmd], capture_output=True, text=True, timeout=timeout)
    return (r.stdout + r.stderr)


# ----------------------------------------------------------------------------- ECN (real)
def qstat(port="swp9"):
    out = dx("leaf1", "tc -s qdisc show dev %s" % port)
    m = re.search(r"marked (\d+) early (\d+) pdrop (\d+)", out)
    return tuple(int(x) for x in m.groups()) if m else (0, 0, 0)


def ecn_run(ecn=1, kmin=30000, kmax=90000, rate=100, secs=6, keep=False):
    if not keep:
        _ecn_config(ecn, kmin, kmax, rate)
    else:
        ecn = int(dx("host1", "sysctl -n net.ipv4.tcp_ecn").strip() or 0) == 1
    _ecn_measure(ecn, kmin, kmax, secs)


def _ecn_config(ecn, kmin, kmax, rate):
    lines = ["nvl reset", "nv set interface swp8-9 bridge domain br_default access 10",
             "nv set interface swp9 qos shaper rate %d" % rate, "nv set qos congestion-control ecn on",
             "nv set qos congestion-control min-threshold %d" % kmin, "nv set qos congestion-control max-threshold %d" % kmax,
             "nv config apply"]
    dx("leaf1", "; ".join(lines), 60)
    for h, ip in (("host1", "10.9.0.1/24"), ("host2", "10.9.0.2/24")):
        dx(h, "ip addr flush dev eth2; ip link set eth2 mtu 1500 up; ip addr add %s dev eth2; sysctl -w net.ipv4.tcp_ecn=%d" % (ip, 1 if ecn else 0))


def _ecn_measure(ecn, kmin, kmax, secs):
    for _ in range(20):
        if "1 received" in dx("host1", "ping -c1 -W1 10.9.0.2"):
            break
        time.sleep(1)
    dx("host2", "pkill iperf3; iperf3 -s -D")
    time.sleep(1)
    m0 = qstat()
    out = dx("host1", "iperf3 -c 10.9.0.2 -t %d -P 4" % secs, secs + 30)
    m1 = qstat()
    mb = re.findall(r"\[SUM\].*?([\d.]+) Mbits/sec\s+(?:\d+\s+)?receiver", out)
    mbps = float(mb[-1]) if mb else 0.0
    marked, early, pdrop = (m1[i] - m0[i] for i in range(3))
    print("ecn=%s mbps=%.0f marked=%d dropped=%d" % ("on" if ecn else "off", mbps, marked, early + pdrop))


# ----------------------------------------------------------------------------- PFC (model)
def pfc_sim(pfc=1, same_prio=1, steps=4000):
    """Two ingress ports feed one switch. Port A carries an incast aggressor (rate 150% of egress 1);
    port B carries a victim flow that goes to an uncongested egress. Without PFC the egress-1 queue overflows
    (drops). With PFC the ingress pauses its sender above XOFF and resumes below XON (no drops). If the
    victim shares the paused priority with the aggressor (same_prio=1) it is paused as well: head-of-line blocking."""
    BUF, XOFF, XON = 100.0, 70.0, 40.0   # packets
    EGRESS = 1.0                         # drain per step
    q = 0.0
    paused_a = False
    paused_v = False
    drops = pauses = 0
    victim_sent = 0.0
    for _ in range(steps):
        agg = 0.0 if paused_a else 1.5
        vic = 0.0 if paused_v else 1.0
        q += agg
        if q > BUF:
            drops += q - BUF
            q = BUF
        q = max(0.0, q - EGRESS)
        victim_sent += vic
        if pfc:
            if not paused_a and q > XOFF:
                paused_a = True
                pauses += 1
                paused_v = bool(same_prio)
            elif paused_a and q < XON:
                paused_a = False
                paused_v = False
    print("pfc=%s same_priority=%s drops=%d pause_events=%d victim_pct=%.0f" % ("on" if pfc else "off", "yes" if same_prio else "no", drops, pauses, 100.0 * victim_sent / steps))


# ----------------------------------------------------------------------------- DCQCN (model)
def dcqcn_sim(n=4, kmin=20.0, kmax=80.0, steps=20000, seed=7):
    """Fluid-ish DCQCN: n senders to one link (capacity 100). The switch marks ECN with RED probability from the queue
    (kmin..kmax, pmax 0.2). A marked packet produces a CNP; the sender cuts its rate by alpha/2 and otherwise
    recovers (fast recovery to the target rate, then additive increase)."""
    rnd = random.Random(seed)
    C = 100.0
    rate = [C * (0.55 + 0.4 * i / max(1, n - 1)) for i in range(n)]   # unfair, over-subscribed start
    target = list(rate)
    alpha = [1.0] * n
    q = qmax = 0.0
    g, rai = 1.0 / 16, 0.4
    tot_hist = []
    for t in range(steps):
        q = max(0.0, q + sum(rate) / 10.0 - C / 10.0)
        qmax = max(qmax, q)
        p = 0.0 if q <= kmin else (1.0 if q >= kmax else 0.2 * (q - kmin) / (kmax - kmin))
        for i in range(n):
            if rnd.random() < 1 - (1 - p) ** max(1, int(rate[i] / 10)):
                alpha[i] = (1 - g) * alpha[i] + g
                target[i] = rate[i]
                rate[i] = max(1.0, rate[i] * (1 - alpha[i] / 2))
            else:
                alpha[i] = (1 - g) * alpha[i]
                if t % 5 == 0:
                    target[i] = min(C, target[i] + rai)
                    rate[i] = (rate[i] + target[i]) / 2
        if t >= steps // 2:
            tot_hist.append(rate[:])
    avg = [sum(r[i] for r in tot_hist) / len(tot_hist) for i in range(n)]
    util = sum(avg) / C
    jain = sum(avg) ** 2 / (n * sum(x * x for x in avg))
    print("senders=%d util=%.2f fairness=%.2f qmax=%.0f kmax=%.0f" % (n, util, jain, qmax, kmax))


# ----------------------------------------------------------------------------- all-reduce (real)
WORKER = r'''
import socket, sys, threading, time
from array import array
rank, n, mb, ips = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(",")
PORT = 29500
L = (mb * 1024 * 1024 // 4 // n) * n
data = array("i", [rank + 1]) * L
ch = L // n
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((ips[rank], PORT)); srv.listen(1)
nxt = socket.socket()
for _ in range(100):
    try:
        nxt.connect((ips[(rank + 1) % n], PORT)); break
    except OSError:
        time.sleep(0.2)
prv, _ = srv.accept()
nxt.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
def recvn(s, k):
    buf = bytearray()
    while len(buf) < k:
        b = s.recv(min(1 << 20, k - len(buf)))
        if not b: raise EOFError
        buf += b
    return bytes(buf)
def step(send_c, recv_c, add):
    out = data[send_c * ch:(send_c + 1) * ch].tobytes()
    th = threading.Thread(target=nxt.sendall, args=(out,)); th.start()
    inc = array("i"); inc.frombytes(recvn(prv, ch * 4)); th.join()
    seg = data[recv_c * ch:(recv_c + 1) * ch]
    if add: seg = array("i", [a + b for a, b in zip(seg, inc)])
    else: seg = inc
    data[recv_c * ch:(recv_c + 1) * ch] = seg
# barrier-ish warmup so every rank is connected
step(0, 0, False) if False else None
t0 = time.time()
for s in range(n - 1): step((rank - s) % n, (rank - s - 1) % n, True)
for s in range(n - 1): step((rank + 1 - s) % n, (rank - s) % n, False)
dt = time.time() - t0
ok = all(v == n * (n + 1) // 2 for v in (data[0], data[L // 2], data[-1]))
size = L * 4
busbw = 2.0 * (n - 1) / n * size * 8 / dt / 1e6
print("RESULT rank=%d time=%.2f busbw=%.0f correct=%s" % (rank, dt, busbw, "yes" if ok else "no"))
'''
HOST_IPS = ["172.16.18.2", "172.16.19.2", "172.16.28.2", "172.16.29.2"]


def allreduce(mb=4, rate=0, down=""):
    n = len(HOST_IPS)
    path = os.path.join(tempfile.mkdtemp(), "ring.py")
    open(path, "w").write(WORKER)
    hosts = ["host%d" % (i + 1) for i in range(n)]
    for h in hosts:
        subprocess.run(["docker", "cp", path, "%s%s:/tmp/ring.py" % (B, h)], capture_output=True)
        dx(h, "tc qdisc del dev eth2 root 2>/dev/null; true")
        if rate:
            dx(h, "tc qdisc add dev eth2 root tbf rate %dmbit burst 64k latency 100ms" % rate)
    if down:
        node, port = down.split(":")
        dx(node, "ip link set %s down" % port)
        time.sleep(8)
    outs = [None] * n

    def go(i):
        outs[i] = dx(hosts[i], "python3 /tmp/ring.py %d %d %d %s" % (i, n, mb, ",".join(HOST_IPS)), 180)
    th = [threading.Thread(target=go, args=(i,)) for i in range(n)]
    [t.start() for t in th]
    [t.join() for t in th]
    if down:
        dx(down.split(":")[0], "ip link set %s up" % down.split(":")[1])
    for h in hosts:
        dx(h, "tc qdisc del dev eth2 root 2>/dev/null; true")
    res = [re.search(r"RESULT rank=(\d+) time=([\d.]+) busbw=(\d+) correct=(\w+)", o or "") for o in outs]
    if not all(res):
        print("allreduce failed: %s" % " | ".join((o or "").strip()[-120:] for o in outs))
        return 1
    worst = max(float(m.group(2)) for m in res)
    bw = min(int(m.group(3)) for m in res)
    ok = all(m.group(4) == "yes" for m in res)
    print("allreduce ranks=%d size=%dMB time=%.2f busbw=%d correct=%s" % (n, mb, worst, bw, "yes" if ok else "no"))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["ecn-run", "pfc-sim", "dcqcn-sim", "allreduce"])
    ap.add_argument("--ecn", type=int, default=1)
    ap.add_argument("--min", type=int, default=30000)
    ap.add_argument("--max", type=int, default=90000)
    ap.add_argument("--rate", type=int, default=None)
    ap.add_argument("--pfc", type=int, default=1)
    ap.add_argument("--same-prio", type=int, default=1)
    ap.add_argument("--senders", type=int, default=4)
    ap.add_argument("--kmin", type=float, default=20.0)
    ap.add_argument("--kmax", type=float, default=80.0)
    ap.add_argument("--mb", type=int, default=4)
    ap.add_argument("--down", default="")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    if a.cmd == "ecn-run":
        ecn_run(a.ecn, a.min, a.max, a.rate or 100, keep=a.keep)
    elif a.cmd == "pfc-sim":
        pfc_sim(a.pfc, a.same_prio)
    elif a.cmd == "dcqcn-sim":
        dcqcn_sim(a.senders, a.kmin, a.kmax)
    else:
        return allreduce(a.mb, a.rate or 0, a.down)
    return 0


if __name__ == "__main__":
    sys.exit(main())
