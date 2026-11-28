# Lab list

Study order: 01 -> 02 -> 03 -> 04 -> 04b -> 05 -> 06 -> 07, then `ib-sim`. Every practice folder holds a `README.md` (the guide), `solution/<node>.nv` (the full NVUE commands per switch), and `hosts.conf`.

Work it out yourself: `make reset`, do the tasks, then `make verify P=NN`. See the solution: `make solve P=NN`.

| Folder | Topic | Start it with |
|---|---|---|
| `p01-first-steps` ... `p07-symmetric-routing` | The seven Cumulus practices, from NVUE basics to symmetric routing | `make up` |
| `ib-sim` | InfiniBand fabric simulator (OpenSM + ibsim) | `make ib-up` |
| `uc1-rail-fabric` | Rail-optimized Ethernet fabric with failover | `make uc UC=1 A=up` |
| `uc2-tenancy` | Multi-tenant isolation with EVPN VNIs | `make up`, then `make uc UC=2 A=up` |
| `uc3-ecmp-elephants` | ECMP polarization with large flows | `make up && make solve P=05`, then `make uc UC=3 A=run` |
| `uc4-ib-fabric-ops` | InfiniBand failover and troubleshooting | `make ib-up`, then `make uc UC=4 A=run` |
| `rdma` | Soft-RoCE (experimental, not working yet) | `make rdma-up` |
| `curriculum` | The 116 use case documents (generated) | [curriculum/README.md](curriculum/README.md) |
