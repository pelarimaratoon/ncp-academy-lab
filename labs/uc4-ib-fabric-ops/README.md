# UC4: InfiniBand fabric operations (SM failover and troubleshooting)

**Scenario:** one leaf-spine uplink goes down. Does the SM re-route? How do you find a faulty link from the counters? It uses the `ibsim` + OpenSM simulator ([labs/ib-sim](../ib-sim/README.md)).

## Run (needs `make ib-up`)
```bash
make uc UC=4 A=run       # the LFT distribution of leaf01: how many destinations per uplink port
make uc UC=4 A=break     # Unlink leaf01[21] + an SM sweep; show the new paths
make uc UC=4 A=restore   # ReLink and sweep
make verify P=uc4        # the whole scenario, automatically
```

## Experiments
1. **Before:** `A=run` -> about `{21: 7, 22: 10, ...}` (the remote destinations are split across the two uplinks).
2. **Break:** `A=break` -> port 21 disappears, all 17 destinations go through port 22; `ibtracert 5 8` now passes through `spine02`.
3. **Find the faulty link (drill):**
   ```bash
   docker exec ncp-ibsim ibsim-cmd PerformanceSet '"leaf01"[1]' PortCounters.SymbolErrorCounter=5000
   make ib-shell          # then: perfquery 2 1   (SymbolErrorCounter goes up)
   ```
   On a real cluster, counters such as SymbolError, LinkDowned, and XmitDiscards are the first clue to a bad cable or transceiver.
4. **Routing engine:** restart the simulator with `docker rm -f ncp-ibsim; docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim` and compare the LFT distribution with `ftree`.
5. The SM is swept again with `pkill -HUP opensm` in this lab (the periodic sweep is turned off); on a real cluster the SM receives traps and sweeps automatically.

## Limits
Subnet management simulation only: there is no RDMA, PKEY enforcement, ibdiagnet, or UFM.
