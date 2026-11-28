"""English overlay, level 6 (101-116)."""
from curriculum.api import E

NOTE = "This is a deterministic MODEL (a laptop has no RoCE/DCB NIC); it shows the behaviour, not hardware numbers."

E(101, title="ECN (RED) marking probability",
  goal="Compute the probability that a switch marks a packet CE at a given queue depth.",
  steps=["RED marks linearly between Kmin and Kmax: p = Pmax x (q - Kmin) / (Kmax - Kmin).", "Compute it for Kmin=30,000 B, Kmax=90,000 B, Pmax=0.02 and a 60,000 B queue.", "Below Kmin nothing is marked; above Kmax every packet is marked."],
  solution="p = 0.02 x 30,000 / 60,000 = 0.01 (1%). At 90,000 B or more marking reaches 100% in common switch ECN implementations.",
  qa=[("Why start marking before the buffer is full?", "So senders slow down before packets are lost; ECN signals congestion without dropping packets.")])

E(102, title="Congestion without ECN: packets are dropped",
  goal="Create a 100 Mbit bottleneck on leaf1 swp9 and see packets dropped when the sender does not use ECN.",
  steps=["On leaf1: `nv set interface swp9 qos shaper rate 100` (an nv-lite lab extension that creates the bottleneck) and enable RED: `nv set qos congestion-control ecn on` with Kmin 30,000 and Kmax 90,000.", "host1 and host2 share subnet 10.9.0.0/24 (VLAN 10) with `tcp_ecn=0`.", "Run 4 iperf3 streams from host1 to host2: `python3 validation/compute.py ecn-run --keep`.", "`nv show qos` on leaf1: marked 0, dropped large."],
  checks=["TCP without ECN: RED drops packets (dropped >= 100), marked 0"],
  qa=[("Why does RED drop packets here?", "Packets without the ECT bit must not be marked, so the only way to signal congestion is to drop them."), ("What do drops do to RDMA?", "RoCE is very sensitive to packet loss (go-back-N), which is why AI networks use ECN/PFC to stay close to zero drop.")])

E(103, title="ECN enabled: marking replaces drops",
  goal="Enable ECN on the senders so the switch marks (CE) instead of dropping on the same bottleneck.",
  steps=["Use the UC-102 configuration (100 Mbit bottleneck + RED ecn).", "Enable ECN on the hosts: `sysctl -w net.ipv4.tcp_ecn=1` (host1 and host2).", "Repeat `python3 validation/compute.py ecn-run --keep`.", "`nv show qos`: hundreds of marks, almost no drops; throughput stays ~95 Mbit."],
  checks=["ECN: marked >= 100, dropped < 100, throughput ~90+ Mbit"],
  qa=[("What does TCP do when it receives ECE?", "It reduces cwnd as on loss but without a retransmission; with RoCE, DCQCN does this through CNPs.")])

E(104, title="Tuning ECN thresholds: low vs high",
  goal="Compare the number of marks with low thresholds (Kmin 5 KB, Kmax 15 KB) and high thresholds (150 KB / 400 KB) under the same load.",
  steps=["Run `python3 validation/compute.py ecn-run --min 5000 --max 15000`.", "Run again with `--min 150000 --max 400000`.", "Compare the marked column: low thresholds mark far more, so queues (latency) are shorter, at the risk of lower throughput if too aggressive."],
  checks=["low thresholds produce >= 5x more marks"],
  qa=[("How do you choose Kmin and Kmax in production?", "Kmin about one hop BDP, Kmax a few times Kmin, then tune with real load tests; too low cuts throughput, too high adds latency and overflow risk.")])

E(105, title="Computing PFC headroom",
  goal="Compute the minimum headroom buffer per port per priority so PFC does not lose packets.",
  steps=["Headroom = 2 x MTU (frames being sent on both sides) + in-flight data during the cable round trip + data during the pause reaction time.", "Parameters: 400 Gbps, MTU 4096 B, 100 m cable (5 ns/m, one way), 1 us reaction time.", "Round-trip in flight = 2 x 500 ns x 50 GB/s = 50,000 B; reaction = 1 us x 50 GB/s = 50,000 B."],
  solution="headroom = 8,192 + 50,000 + 50,000 = 108,192 bytes per port per lossless priority. With 64 ports x 2 priorities that is over 13 MB just for headroom.",
  qa=[("Why does a longer cable need more headroom?", "More data is still in flight after the pause frame is sent; headroom must absorb it to avoid drops."), ("What happens with too little headroom?", "Drops in a lossless network, which breaks the RoCE assumption and triggers large retransmissions.")])

E(106, title="RoCE configuration drill: PFC + ECN on Cumulus",
  goal="Memorize the RoCE QoS configuration flow on NVIDIA Spectrum/Cumulus switches.",
  steps=["Write the command that enables the lossless RoCE profile.", "Write the command that sets the ECN thresholds per traffic class.", "Write the command that checks PFC and pause counters.", "Compare with the key; always verify syntax against your release documentation."],
  drill=["Enables the built-in RoCE profile (PFC on priority 3 and ECN) in lossless mode.", "Sets ECN/RED thresholds for the RoCE traffic class; the profile name and syntax can differ per release.",
         "Checks RoCE and PFC state; the pause counters (tx/rx) show which port is pausing.", "In this lab's nv-lite the command is rendered as `tc qdisc ... red ecn` on all swp ports; PFC is recorded but not enforced (veth has no DCB)."],
  qa=[("Why does RoCE use PFC and ECN together?", "ECN keeps queues short by slowing senders (DCQCN); PFC is the lossless safety net so bursts do not drop.")])

E(107, title="PFC: lossless vs lossy (model)",
  goal="Show that PFC turns buffer overflow into pause so no packet is dropped. " + NOTE,
  steps=["Run `python3 validation/compute.py pfc-sim --pfc 0`: a 150% incast produces thousands of drops.", "Run `--pfc 1`: 0 drops and pause events (XOFF/XON).", "Change the XOFF/XON thresholds in `pfc_sim()` to see the effect."],
  checks=["without PFC: buffer overflow, drops > 0", "with PFC: 0 drops, pause events present"],
  qa=[("What is the risk of PFC?", "Pause spreads backwards (head-of-line blocking, PFC storm, deadlock); hence the watchdog and ECN so that pauses are rare.")])

E(108, title="Head-of-line blocking caused by PFC (model)",
  goal="Show that a victim sharing the aggressor's priority is paused too, and that a separate priority saves it. " + NOTE,
  steps=["`pfc-sim --pfc 1 --same-prio 1`: the victim gets only about 67%.", "`pfc-sim --pfc 1 --same-prio 0`: victim 100% because only the aggressor's priority is paused.", "Conclusion: separate traffic classes (priorities) and do not make all traffic lossless."],
  checks=["same priority: victim 50-79%", "different priority: victim 100%"],
  qa=[("How does a PFC storm happen?", "A stuck NIC/switch keeps sending pause so the pause spreads over the whole fabric; the PFC watchdog cuts the stuck priority.")])

E(109, title="DCQCN converges to a fair share (model)",
  goal="Model 4 RoCE senders using ECN/CNP to share one 100-unit link with high, fair utilization. " + NOTE,
  steps=["Run `python3 validation/compute.py dcqcn-sim`.", "Output: util (total rate / capacity), fairness (Jain index), qmax.", "Read `dcqcn_sim()` to see the alpha/2 rate cut and the recovery."],
  checks=["utilization >= 0.9 and fairness >= 0.9"],
  qa=[("What does the CNP do?", "Congestion Notification Packet: the receiver sends it to the sender after receiving CE packets; the sender cuts its rate by a factor alpha/2.")])

E(110, title="ECN thresholds set the queue depth (model)",
  goal="Prove that a low Kmax keeps the queue short under DCQCN. " + NOTE,
  steps=["`dcqcn-sim --kmin 5 --kmax 15` and `dcqcn-sim --kmin 60 --kmax 200`.", "Compare qmax: low thresholds give a much smaller maximum queue.", "Utilization stays high in both."],
  checks=["low thresholds: smaller maximum queue"],
  qa=[("Why does a short queue matter for AI?", "Tail latency slows every collective iteration; one slow link holds back the whole job.")])

E(111, title="Designing a lossless network: ECN, PFC or adaptive routing?",
  goal="Choose the right combination of congestion mechanisms for an AI training fabric.",
  steps=["Write the goals: near-zero drop, low tail latency, no deadlock.", "Map the roles of ECN, PFC, adaptive routing/packet spraying and buffers.", "Decide where each is configured (NIC, leaf, spine)."],
  solution="""ECN + DCQCN : sender rate control, keeps queues short (the primary tool).
PFC         : lossless safety net on the RoCE priority only; XOFF threshold above the ECN threshold so ECN reacts first.
Adaptive routing / spraying : spreads load across uplinks (UC-093 shows ECMP polarization), reducing local congestion.
Buffer/headroom : compute per port (UC-105).
Operations  : PFC watchdog, monitor pause/ECN counters, separate traffic classes (UC-108).""",
  qa=[("Why must the ECN threshold be below XOFF?", "So senders already slow down before PFC needs to pause; PFC is left for bursts that ECN had no time to control.")])

E(112, title="4-node ring all-reduce over the fabric",
  goal="Run a real ring all-reduce (reduce-scatter + all-gather) over TCP between host1-host4 on the BGP fabric and verify the sum is correct.",
  steps=["Make sure the BGP unnumbered fabric is up (`make solve P=05`, wait ~25 s).", "Run `python3 validation/compute.py allreduce --mb 4`.", "Each rank holds the value rank+1; the result is correct when every element = 1+2+3+4 = 10 (correct=yes).", "busbw = 2(n-1)/n x size / time; similar to the nccl-tests metric."],
  checks=["4-rank all-reduce completes with the correct result"],
  qa=[("How is this different from NCCL?", "This is a Python ring all-reduce on CPU; NCCL uses GPUs, NVLink and RDMA. The traffic pattern and busbw formula are the same so the fabric can be tested before GPUs are available.")])

E(113, title="One slow link slows the whole all-reduce",
  goal="Limit every host to 30 Mbit and watch the busbw of the whole job collapse (straggler).",
  steps=["Run a healthy all-reduce: `python3 validation/compute.py allreduce --mb 4` (hundreds of Mbit).", "Run with a limit: `--rate 30` caps every host's eth2 at 30 Mbit (tbf).", "Compare busbw: the job runs at the speed of the slowest link."],
  checks=["healthy busbw >= 5x limited busbw"],
  qa=[("Why does one slow link affect everyone?", "Collectives are synchronous: every step waits for the slowest rank, so the whole job moves at the worst link.")])

E(114, title="All-reduce survives an uplink failure",
  goal="Bring down one leaf1 uplink and confirm the all-reduce still completes correctly over the other ECMP path.",
  steps=["The BGP unnumbered fabric is up (`make solve P=05`).", "Run `python3 validation/compute.py allreduce --mb 4 --down leaf1:swp1` (swp1 is shut down, then waits 8 seconds).", "BGP withdraws the swp1 path; traffic uses swp2 and the result stays correct."],
  checks=["all-reduce completes correctly while leaf1:swp1 is down"],
  qa=[("Why can a real NCCL job still fail?", "BGP convergence/timers can be slower than the NCCL timeout; that is why BFD and fast timers matter (UC-048).")])

E(115, title="NCCL all-reduce algbw and busbw",
  goal="Compute the algorithm and bus bandwidth of an 8-GPU all-reduce.",
  steps=["algbw = data size / time. busbw = algbw x 2(n-1)/n for all-reduce.", "Example: n = 8 GPUs, 1 GiB, finished in 6 ms.", "Compute busbw in GB/s (1 GiB = 1.073741824 GB)."],
  solution="algbw = 1.0737 GB / 0.006 s = 178.96 GB/s; busbw = 178.96 x 14/8 = 313.2 GB/s. busbw is compared with the link/NVLink speed to judge efficiency.",
  qa=[("Why use busbw instead of algbw?", "busbw does not depend on the number of ranks, so it can be compared directly with hardware bandwidth.")])

E(116, title="Compute benchmark drill: nccl-tests, ib_write_bw, dcgmi",
  goal="Memorize the GPU cluster validation commands (not executed: needs real GPUs/NICs).",
  steps=["Write the command that runs an 8-GPU all-reduce.", "Write the command that measures NIC bandwidth.", "Write the GPU diagnostic commands."],
  drill=["nccl-tests: sizes 8 B to 8 GiB, factor 2, 8 GPUs; look at the busbw column.", "Two nodes, 16 ranks (one GPU per rank); the result crosses the Ethernet/IB fabric.",
         "Measures RDMA Write bandwidth on one NIC; it should be close to line rate.", "Level 3 GPU diagnostics and the topology matrix (NVLink/PCIe/NUMA).", "Environment variables to see which transport NCCL uses and to choose the NIC."],
  qa=[("What is the correct validation order?", "GPU diagnostics, NIC benchmark (ib_write_bw), then single-node NCCL, then multi-node; never start from a training job.")])
