"""Level 6 - Specialist (101-116): congestion (ECN, PFC, DCQCN) and distributed compute (all-reduce)."""
import os

from curriculum.api import U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = "python3 %s/validation/compute.py " % ROOT
ARE = "Congestion & lossless"
ARC = "Distributed compute"

ECN_LEAF = ["nv set interface swp8-9 bridge domain br_default access 10", "nv set interface swp9 qos shaper rate 100",
            "nv set qos congestion-control ecn on", "nv set qos congestion-control min-threshold 30000", "nv set qos congestion-control max-threshold 90000"]


def ecn_hosts(flag):
    f = "ip addr flush dev eth2; ip link set eth2 mtu 1500 up; ip addr add %s dev eth2; sysctl -w net.ipv4.tcp_ecn=" + str(flag)
    return {"host1": f % "10.9.0.1/24", "host2": f % "10.9.0.2/24"}


MODEL_NOTE = "This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers."

U(id=101, level=6, area=ARE, src="Day 3 (QoS/RoCE), Day 1 U2", kind="CALC", mins=15,
  title="ECN (RED) marking probability",
  goal="Compute the probability that a switch marks a packet CE at a given queue depth.",
  steps=["RED marks linearly between Kmin and Kmax: p = Pmax x (q - Kmin) / (Kmax - Kmin).", "Compute it for Kmin=30,000 B, Kmax=90,000 B, Pmax=0.02 and a 60,000 B queue.", "Below Kmin nothing is marked; above Kmax every packet is marked."],
  calc="0.02*(60000-30000)/(90000-30000)", expect=0.01, tol=1e-9,
  solution="p = 0.02 x 30,000 / 60,000 = 0.01 (1%). At 90,000 B or more marking reaches 100% in common switch ECN implementations.",
  qa=[("Why start marking before the buffer is full?", "So senders slow down before packets are lost; ECN signals congestion without dropping packets.")])

U(id=102, level=6, area=ARE, src="Day 3 (QoS/RoCE), lab ECN", kind="RUN", lab="bootcamp", mins=25,
  title="Congestion without ECN: packets are dropped",
  goal="Create a 100 Mbit bottleneck on leaf1 swp9 and see packets dropped when the sender does not use ECN.",
  steps=["On leaf1: `nv set interface swp9 qos shaper rate 100` (an nv-lite lab extension that creates the bottleneck) and enable RED: `nv set qos congestion-control ecn on` with Kmin 30,000 and Kmax 90,000.", "host1 and host2 share subnet 10.9.0.0/24 (VLAN 10) with `tcp_ecn=0`.", "Run 4 iperf3 streams from host1 to host2: `python3 validation/compute.py ecn-run --keep`.", "`nv show qos` on leaf1: marked 0, dropped large."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(0), timeout=90,
  checks=[("local", CP + "ecn-run --keep", r"ecn=off .*marked=0 dropped=([1-9]\d{2,})", "TCP without ECN: RED drops packets (dropped >= 100), marked 0")],
  qa=[("Why does RED drop packets here?", "Packets without the ECT bit must not be marked, so the only way to signal congestion is to drop them."), ("What do drops do to RDMA?", "RoCE is very sensitive to packet loss (go-back-N), which is why AI networks use ECN/PFC to stay close to zero drop.")])

U(id=103, level=6, area=ARE, src="Day 3 (QoS/RoCE), lab ECN", kind="RUN", lab="bootcamp", mins=25,
  title="ECN enabled: marking replaces drops",
  goal="Enable ECN on the senders so the switch marks (CE) instead of dropping on the same bottleneck.",
  steps=["Use the UC-102 configuration (100 Mbit bottleneck + RED ecn).", "Enable ECN on the hosts: `sysctl -w net.ipv4.tcp_ecn=1` (host1 and host2).", "Repeat `python3 validation/compute.py ecn-run --keep`.", "`nv show qos`: hundreds of marks, almost no drops; throughput stays ~95 Mbit."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(1), timeout=90,
  checks=[("local", CP + "ecn-run --keep", r"ecn=on mbps=(9\d|8\d) marked=([1-9]\d{2,}) dropped=\d{1,2}\s*$", "ECN: marked >= 100, dropped < 100, throughput ~90+ Mbit")],
  qa=[("What does TCP do when it receives ECE?", "It reduces cwnd as on loss but without a retransmission; with RoCE, DCQCN does this through CNPs.")])

U(id=104, level=6, area=ARE, src="Day 3 (QoS/RoCE), tuning", kind="RUN", lab="bootcamp", mins=30,
  title="Tuning ECN thresholds: low vs high",
  goal="Compare the number of marks with low thresholds (Kmin 5 KB, Kmax 15 KB) and high thresholds (150 KB / 400 KB) under the same load.",
  steps=["Run `python3 validation/compute.py ecn-run --min 5000 --max 15000`.", "Run again with `--min 150000 --max 400000`.", "Compare the marked column: low thresholds mark far more, so queues (latency) are shorter, at the risk of lower throughput if too aggressive."],
  setup={"leaf1": ECN_LEAF}, hosts=ecn_hosts(1), timeout=120,
  checks=[("local", "a=$(%secn-run --min 5000 --max 15000 | sed 's/.*marked=\\([0-9]*\\).*/\\1/'); b=$(%secn-run --min 150000 --max 400000 | sed 's/.*marked=\\([0-9]*\\).*/\\1/'); echo low=$a high=$b; [ $a -gt $((b*5)) ] && echo LOW_MARKS_MORE" % (CP, CP), r"LOW_MARKS_MORE", "low thresholds produce >= 5x more marks")],
  qa=[("How do you choose Kmin and Kmax in production?", "Kmin about one hop BDP, Kmax a few times Kmin, then tune with real load tests; too low cuts throughput, too high adds latency and overflow risk.")])

U(id=105, level=6, area=ARE, src="Day 1 U2, Day 3 (PFC)", kind="CALC", mins=20,
  title="Computing PFC headroom",
  goal="Compute the minimum headroom buffer per port per priority so PFC does not lose packets.",
  steps=["Headroom = 2 x MTU (frames being sent on both sides) + in-flight data during the cable round trip + data during the pause reaction time.", "Parameters: 400 Gbps, MTU 4096 B, 100 m cable (5 ns/m, one way), 1 us reaction time.", "Round-trip in flight = 2 x 500 ns x 50 GB/s = 50,000 B; reaction = 1 us x 50 GB/s = 50,000 B."],
  calc="2*4096 + 2*100*5e-9*(400e9/8) + 1e-6*(400e9/8)", expect=108192, tol=1,
  solution="headroom = 8,192 + 50,000 + 50,000 = 108,192 bytes per port per lossless priority. With 64 ports x 2 priorities that is over 13 MB just for headroom.",
  qa=[("Why does a longer cable need more headroom?", "More data is still in flight after the pause frame is sent; headroom must absorb it to avoid drops."), ("What happens with too little headroom?", "Drops in a lossless network, which breaks the RoCE assumption and triggers large retransmissions.")])

U(id=106, level=6, area=ARE, src="Day 3 (QoS/RoCE)", kind="DRILL", mins=25,
  title="RoCE configuration drill: PFC + ECN on Cumulus",
  goal="Memorize the RoCE QoS configuration flow on NVIDIA Spectrum/Cumulus switches.",
  steps=["Write the command that enables the lossless RoCE profile.", "Write the command that sets the ECN thresholds per traffic class.", "Write the command that checks PFC and pause counters.", "Compare with the key; always verify syntax against your release documentation."],
  drill=[("nv set qos roce enable on\nnv set qos roce mode lossless\nnv config apply", "Enables the built-in RoCE profile (PFC on priority 3 and ECN) in lossless mode."),
         ("nv set qos congestion-control default-global traffic-class 3 min-threshold 500000 max-threshold 1500000 ecn enabled", "Sets ECN/RED thresholds for the RoCE traffic class; the profile name and syntax can differ per release."),
         ("nv show qos roce\nnv show qos pfc\nnv show interface swp1 qos pfc", "Checks RoCE and PFC state; the pause counters (tx/rx) show which port is pausing."),
         ("nv set qos congestion-control ecn on   # in this lab's nv-lite", "In this lab's nv-lite the command is rendered as `tc qdisc ... red ecn` on all swp ports; PFC is recorded but not enforced (veth has no DCB).")],
  qa=[("Why does RoCE use PFC and ECN together?", "ECN keeps queues short by slowing senders (DCQCN); PFC is the lossless safety net so bursts do not drop.")])

U(id=107, level=6, area=ARE, src="Day 3 (PFC), model", kind="RUN", lab="model", mins=20,
  title="PFC: lossless vs lossy (model)",
  goal="Show that PFC turns buffer overflow into pause so no packet is dropped. " + MODEL_NOTE,
  steps=["Run `python3 validation/compute.py pfc-sim --pfc 0`: a 150% incast produces thousands of drops.", "Run `--pfc 1`: 0 drops and pause events (XOFF/XON).", "Change the XOFF/XON thresholds in `pfc_sim()` to see the effect."],
  checks=[("local", CP + "pfc-sim --pfc 0", r"pfc=off .*drops=([1-9]\d+) pause_events=0", "without PFC: buffer overflow, drops > 0"), ("local", CP + "pfc-sim --pfc 1", r"pfc=on .*drops=0 pause_events=([1-9]\d*)", "with PFC: 0 drops, pause events present")],
  qa=[("What is the risk of PFC?", "Pause spreads backwards (head-of-line blocking, PFC storm, deadlock); hence the watchdog and ECN so that pauses are rare.")])

U(id=108, level=6, area=ARE, src="Day 3 (PFC), model", kind="RUN", lab="model", mins=20,
  title="Head-of-line blocking caused by PFC (model)",
  goal="Show that a victim sharing the aggressor's priority is paused too, and that a separate priority saves it. " + MODEL_NOTE,
  steps=["`pfc-sim --pfc 1 --same-prio 1`: the victim gets only about 67%.", "`pfc-sim --pfc 1 --same-prio 0`: victim 100% because only the aggressor's priority is paused.", "Conclusion: separate traffic classes (priorities) and do not make all traffic lossless."],
  checks=[("local", CP + "pfc-sim --pfc 1 --same-prio 1", r"same_priority=yes .*victim_pct=([5-7]\d)\s*$", "same priority: victim 50-79%"), ("local", CP + "pfc-sim --pfc 1 --same-prio 0", r"same_priority=no .*victim_pct=100", "different priority: victim 100%")],
  qa=[("How does a PFC storm happen?", "A stuck NIC/switch keeps sending pause so the pause spreads over the whole fabric; the PFC watchdog cuts the stuck priority.")])

U(id=109, level=6, area=ARE, src="Day 3 (RoCE/DCQCN), model", kind="RUN", lab="model", mins=25,
  title="DCQCN converges to a fair share (model)",
  goal="Model 4 RoCE senders using ECN/CNP to share one 100-unit link with high, fair utilization. " + MODEL_NOTE,
  steps=["Run `python3 validation/compute.py dcqcn-sim`.", "Output: util (total rate / capacity), fairness (Jain index), qmax.", "Read `dcqcn_sim()` to see the alpha/2 rate cut and the recovery."],
  checks=[("local", CP + "dcqcn-sim", r"util=(0\.9\d|1\.0\d) fairness=(0\.9\d|1\.00)", "utilization >= 0.9 and fairness >= 0.9")],
  qa=[("What does the CNP do?", "Congestion Notification Packet: the receiver sends it to the sender after receiving CE packets; the sender cuts its rate by a factor alpha/2.")])

U(id=110, level=6, area=ARE, src="Day 3 (RoCE/DCQCN), tuning", kind="RUN", lab="model", mins=25,
  title="ECN thresholds set the queue depth (model)",
  goal="Prove that a low Kmax keeps the queue short under DCQCN. " + MODEL_NOTE,
  steps=["`dcqcn-sim --kmin 5 --kmax 15` and `dcqcn-sim --kmin 60 --kmax 200`.", "Compare qmax: low thresholds give a much smaller maximum queue.", "Utilization stays high in both."],
  checks=[("local", "a=$(%sdcqcn-sim --kmin 5 --kmax 15 | sed 's/.*qmax=\\([0-9]*\\).*/\\1/'); b=$(%sdcqcn-sim --kmin 60 --kmax 200 | sed 's/.*qmax=\\([0-9]*\\).*/\\1/'); echo low=$a high=$b; [ $a -lt $b ] && echo LOW_QUEUE_SMALLER" % (CP, CP), r"LOW_QUEUE_SMALLER", "low thresholds: smaller maximum queue")],
  qa=[("Why does a short queue matter for AI?", "Tail latency slows every collective iteration; one slow link holds back the whole job.")])

U(id=111, level=6, area=ARE, src="Day 3, Day 1 U2", kind="THEORY", mins=30,
  title="Designing a lossless network: ECN, PFC or adaptive routing?",
  goal="Choose the right combination of congestion mechanisms for an AI training fabric.",
  steps=["Write the goals: near-zero drop, low tail latency, no deadlock.", "Map the roles of ECN, PFC, adaptive routing/packet spraying and buffers.", "Decide where each is configured (NIC, leaf, spine)."],
  solution="""ECN + DCQCN : sender rate control, keeps queues short (the primary tool).
PFC         : lossless safety net on the RoCE priority only; XOFF threshold above the ECN threshold so ECN reacts first.
Adaptive routing / spraying : spreads load across uplinks (UC-093 shows ECMP polarization), reducing local congestion.
Buffer/headroom : compute per port (UC-105).
Operations  : PFC watchdog, monitor pause/ECN counters, separate traffic classes (UC-108).""",
  qa=[("Why must the ECN threshold be below XOFF?", "So senders already slow down before PFC needs to pause; PFC is left for bursts that ECN had no time to control.")])

U(id=112, level=6, area=ARC, src="Day 1 U1-U2 (collective), lab compute", kind="RUN", lab="bootcamp", mins=30,
  title="4-node ring all-reduce over the fabric",
  goal="Run a real ring all-reduce (reduce-scatter + all-gather) over TCP between host1-host4 on the BGP fabric and verify the sum is correct.",
  steps=["Make sure the BGP unnumbered fabric is up (`make solve P=05`, wait ~25 s).", "Run `python3 validation/compute.py allreduce --mb 4`.", "Each rank holds the value rank+1; the result is correct when every element = 1+2+3+4 = 10 (correct=yes).", "busbw = 2(n-1)/n x size / time; similar to the nccl-tests metric."],
  base="p05-bgp-unnumbered", wait=25, timeout=120,
  checks=[("local", CP + "allreduce --mb 4", r"allreduce ranks=4 .*busbw=([1-9]\d*) correct=yes", "4-rank all-reduce completes with the correct result")],
  qa=[("How is this different from NCCL?", "This is a Python ring all-reduce on CPU; NCCL uses GPUs, NVLink and RDMA. The traffic pattern and busbw formula are the same so the fabric can be tested before GPUs are available.")])

U(id=113, level=6, area=ARC, src="Day 1 U2 (collective), performa", kind="RUN", lab="bootcamp", mins=30,
  title="One slow link slows the whole all-reduce",
  goal="Limit every host to 30 Mbit and watch the busbw of the whole job collapse (straggler).",
  steps=["Run a healthy all-reduce: `python3 validation/compute.py allreduce --mb 4` (hundreds of Mbit).", "Run with a limit: `--rate 30` caps every host's eth2 at 30 Mbit (tbf).", "Compare busbw: the job runs at the speed of the slowest link."],
  base="p05-bgp-unnumbered", wait=25, timeout=180,
  checks=[("local", "a=$(%sallreduce --mb 4 | sed 's/.*busbw=\\([0-9]*\\).*/\\1/'); b=$(%sallreduce --mb 4 --rate 30 | sed 's/.*busbw=\\([0-9]*\\).*/\\1/'); echo healthy=$a limited=$b; [ $a -gt $((b*5)) ] && echo DEGRADE_VISIBLE" % (CP, CP), r"DEGRADE_VISIBLE", "healthy busbw >= 5x limited busbw")],
  qa=[("Why does one slow link affect everyone?", "Collectives are synchronous: every step waits for the slowest rank, so the whole job moves at the worst link.")])

U(id=114, level=6, area=ARC, src="Day 4 (BGP ECMP), UC1", kind="RUN", lab="bootcamp", mins=30,
  title="All-reduce survives an uplink failure",
  goal="Bring down one leaf1 uplink and confirm the all-reduce still completes correctly over the other ECMP path.",
  steps=["The BGP unnumbered fabric is up (`make solve P=05`).", "Run `python3 validation/compute.py allreduce --mb 4 --down leaf1:swp1` (swp1 is shut down, then waits 8 seconds).", "BGP withdraws the swp1 path; traffic uses swp2 and the result stays correct."],
  base="p05-bgp-unnumbered", wait=25, timeout=180,
  checks=[("local", CP + "allreduce --mb 4 --down leaf1:swp1", r"allreduce ranks=4 .*correct=yes", "all-reduce completes correctly while leaf1:swp1 is down")],
  qa=[("Why can a real NCCL job still fail?", "BGP convergence/timers can be slower than the NCCL timeout; that is why BFD and fast timers matter (UC-048).")])

U(id=115, level=6, area=ARC, src="Day 1 U1-U2 (NCCL)", kind="CALC", mins=20,
  title="NCCL all-reduce algbw and busbw",
  goal="Compute the algorithm and bus bandwidth of an 8-GPU all-reduce.",
  steps=["algbw = data size / time. busbw = algbw x 2(n-1)/n for all-reduce.", "Example: n = 8 GPUs, 1 GiB, finished in 6 ms.", "Compute busbw in GB/s (1 GiB = 1.073741824 GB)."],
  calc="round(1.073741824/0.006*2*7/8, 1)", expect=313.2, tol=0.1,
  solution="algbw = 1.0737 GB / 0.006 s = 178.96 GB/s; busbw = 178.96 x 14/8 = 313.2 GB/s. busbw is compared with the link/NVLink speed to judge efficiency.",
  qa=[("Why use busbw instead of algbw?", "busbw does not depend on the number of ranks, so it can be compared directly with hardware bandwidth.")])

U(id=116, level=6, area=ARC, src="Day 1 U1, Day 2 hands-on, performa", kind="DRILL", mins=30,
  title="Compute benchmark drill: nccl-tests, ib_write_bw, dcgmi",
  goal="Memorize the GPU cluster validation commands (not executed: needs real GPUs/NICs).",
  steps=["Write the command that runs an 8-GPU all-reduce.", "Write the command that measures NIC bandwidth.", "Write the GPU diagnostic commands."],
  drill=[("./build/all_reduce_perf -b 8 -e 8G -f 2 -g 8", "nccl-tests: sizes 8 B to 8 GiB, factor 2, 8 GPUs; look at the busbw column."),
         ("mpirun -np 16 -H n1:8,n2:8 ./build/all_reduce_perf -b 1G -e 8G -f 2 -g 1", "Two nodes, 16 ranks (one GPU per rank); the result crosses the Ethernet/IB fabric."),
         ("ib_write_bw -d mlx5_0 -a --report_gbits   # server; then from the client: ib_write_bw -d mlx5_0 <server>", "Measures RDMA Write bandwidth on one NIC; it should be close to line rate."),
         ("dcgmi diag -r 3\nnvidia-smi topo -m", "Level 3 GPU diagnostics and the topology matrix (NVLink/PCIe/NUMA)."),
         ("NCCL_DEBUG=INFO NCCL_IB_HCA=mlx5 NCCL_SOCKET_IFNAME=eth0 ./all_reduce_perf ...", "Environment variables to see which transport NCCL uses and to choose the NIC.")],
  qa=[("What is the correct validation order?", "GPU diagnostics, NIC benchmark (ib_write_bw), then single-node NCCL, then multi-node; never start from a training job.")])
