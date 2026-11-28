# UC1: A rail-optimized Ethernet fabric for GPU servers + failover

**Scenario:** 4 GPU servers, each with 4 NICs. NIC N of every server connects to **rail leaf N**; every leaf connects to 2 spines. Training clusters use this pattern so that "rail-aligned" NCCL traffic (NIC1 between servers) takes just one leaf hop, while cross-rail traffic goes through a spine.

```
        spine1            spine2            ASN 65000 (shared)
     /  |   |  \       /  |   |  \
 leaf1 leaf2 leaf3 leaf4   (rails 1..4, ASN 65001-65004, BGP unnumbered + BFD)
   |     |     |     |
  gpuS eth1..eth4  -> 10.<rail>.<server>.1/31 (MTU 9000), leaf swpS = 10.<rail>.<server>.0/31
```

## Run
```bash
make uc UC=1 A=up        # deploy the new topology (6 switches + 4 servers), apply the config, set up the servers
make verify P=uc1        # automatic checks + measure the failover
make uc UC=1 A=down
```
The topology also shows up in the UI (`make ui`, pick `ncp-uc1`).

## Experiments
1. **Rail-local vs cross-rail:** `docker exec clab-ncp-uc1-gpu1 traceroute -n -s 10.1.1.1 10.1.2.1` (one hop: leaf1), then `... 10.2.2.1` (leaf1, spine, leaf2). Every NIC has its own routing table (`ip rule`), so packets leave on the NIC that matches their source address.
2. **ECMP:** `docker exec -it clab-ncp-uc1-leaf1 vtysh -c "show ip route 10.2.2.0/31"` (two link-local next hops, one per spine).
3. **Failover:** `python3 validation/usecases.py uc1-failover` shuts down the uplink in use while a ping every 50 ms is running, then reports the outage. Test result: about 100 ms (2 of 400 packets).
4. **Without BFD:** remove `bfd enable on` on one leaf, apply, and repeat experiment 3: the outage is now set by the BGP timers (hold 9 s under `frr defaults datacenter`).

## What you learn
- Why AI fabrics use eBGP + ECMP without L2 stretch, and why sub-second convergence matters (a training job stops when a collective stalls).
- What is **not** validated: PFC/ECN/DCQCN, 400G speeds, and the ASIC hash policy (here it is the Linux kernel hash).
