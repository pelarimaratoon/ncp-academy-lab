# UC3: ECMP polarization on elephant flows

**Scenario:** training traffic consists of a few large flows. If the switch hashes only on source/destination IP (L3), 16 flows between two servers land on **one** uplink; if it hashes the 5-tuple (L4, ports included), the flows spread out. The lab measures the bytes per uplink on leaf1.

## Run (needs `make up && make solve P=05`)
```bash
make uc UC=3 A=run       # or: make verify P=uc3
```
Example measured result (4 seconds, 16 iperf3 flows host1 -> host3):

| Hash policy | swp1 | swp2 |
|---|---|---|
| L3 (src/dst IP) | 0.0% | 100.0% |
| L4 (5-tuple) | 49-65% | 35-51% |

## Experiments
1. Change the number of flows in `validation/usecases.py` (`flows=`): with 2 flows, the chance that both land on the same path is high.
2. On leaf1: `sysctl net.ipv4.fib_multipath_hash_policy` (0 = L3, 1 = L4). nv-lite sets it to 1.
3. Relate it to AI fabric product features such as flowlet/dynamic load balancing or packet spraying: they are the answer to this polarization.

## MTU note
The containerlab link gives hosts an MTU of 9500, larger than the switch port (9216), so TCP fails (segments that are too large are dropped). The lab scripts set `eth2` to 1500 (bootcamp) and 9000 (UC1). This is a real example of a failure caused by an inconsistent MTU.
