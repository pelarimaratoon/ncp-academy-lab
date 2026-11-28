# InfiniBand lab: simulated subnet manager

**Material:** Day 2 Units 1-5 and the hands-on exercises (Practices 1-5). This simulator runs **ibsim** (a fake fabric) + **OpenSM** + `infiniband-diags` with a rail-optimized fat-tree topology in the NCP style: 4 servers `dgx01-04` with 4 HCAs each (`mlx5_0..3`, one HCA per rail to one leaf), 4 leaves, 2 spines, and `ufm01`, which runs the SM.

```bash
make ib-up                       # wait ~10 seconds
make ib-shell                    # a shell as "dgx01 mlx5_0"
make ib-shell NODE="dgx02 mlx5_1"
make verify P=ib
```
Inside the shell the tools run as if they were on that node. Without a shell: `docker exec ncp-ibsim ibhost "dgx01 mlx5_0" ibstat`.

## Exercises (equivalent to the material's hands-on)
1. **Identification** (P1): `ibstat` (LID, SM lid, state), `ibhosts`, `ibswitches`.
2. **Physical/link** (P2): `iblinkinfo | head -20`, `ibportstate 2 1`, then `perfquery 2 1` (the counters of port 1 on leaf01, LID 2).
3. **Subnet manager** (P4): `sminfo`, `saquery -s`, `ibroute 2` (the Linear Forwarding Table of leaf01).
4. **Routing and topology** (P5): `ibtracert 5 8` (the path from LID 5 to LID 8: leaf -> spine -> leaf because they are on different rails). Compare with `ibtracert 5 12` (dgx02 mlx5_0 is on the same leaf, so no spine; you can check the LIDs with `iblinkinfo`).
5. **Routing engine:** `docker rm -f ncp-ibsim; docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`, then compare `ibroute`. Default: `ftree,updn`.
6. **Partitions (PKEY):** edit `/etc/opensm/partitions.conf` in the container (a tenant example: `tenant_a=0x0002, ipoib : <portguid>=full, ...;`) then `pkill -HUP opensm`. Learn the format; PKEY enforcement is **not** simulated.

## Simulator limits (honest)
- Present: discovery, LID/GUID, forwarding tables, basic counters, SM failover logic.
- Absent: RDMA (`ib_write_bw/lat`), `ibping` between hosts (it needs a ping server on the HCA), `smpquery pkey`, PKey table queries to the SA, `ibdiagnet`, UFM, and real link speeds (shown as 2.5 Gbps).
- The speeds are 100% simulated; do not use the results for sizing.
