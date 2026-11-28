# RDMA lab (Soft-RoCE): EXPERIMENTAL, not working yet

> **Honest status:** this lab creates a software RDMA device (`rdma_rxe`) on two hosts, but **RDMA data transfer (`ib_write_bw`) does not work yet in any runtime that was tested**. What works: the module loads, an `rxe` device is created on each host, RoCEv2 GIDs appear, and IP ping between the hosts through the switch works. What fails is in the findings table. Do not use it to measure anything; use it as material for exploration and debugging.

## Topology
```
rdma1 (172.16.50.1) --- swp1 [leaf1, VLAN 50] swp2 --- rdma2 (172.16.50.2)      host MTU 9000
```
The hosts use an Ubuntu image (`ncp-lab/rdma-host`, containing `perftest`, `rdma-core`, and `ibverbs-utils`) because Alpine has no `perftest`.

## How to run
Prerequisite: a runtime with the `rdma_rxe` module (Docker Desktop does not have it; see the `rdma-rxe` line of `make preflight`).

Colima (after `modprobe rdma_rxe`, see [docs/runtime.md](../../docs/runtime.md)) or OrbStack:
```bash
export DOCKER_CONTEXT=colima-ncp      # or orbstack
make rdma-up                           # deploy, configure the switch, create the rxe device on each host
docker exec clab-ncp-rdma-rdma1 rdma link show
docker exec clab-ncp-rdma-rdma1 ibv_devices
make rdma-test                         # ib_write_bw and ib_write_lat from rdma2 to rdma1
make rdma-down
```

## Test findings (2026-11-27, Apple M5)

| Runtime | Result |
|---|---|
| Docker Desktop | no `rdma_rxe` module |
| Colima (Ubuntu 6.8) | the device is created, a RoCEv2 GID exists, and `rdma link` is ACTIVE; `ib_write_bw` fails (`Failed status 5`, WR flushed) and no UDP 4791 packets are seen on `eth1`. The same test run directly in the VM (two netns + veth, no container) also fails, so the cause is in the VM's rxe kernel, not in this lab. Disabling checksum offload and using `-m 1024`/MTU 9000 did not help. The `rdma system set netns exclusive` mode makes the device invisible in the container; `rdma dev set ... netns` is not supported by rxe |
| OrbStack (7.2) | the device is created; opening `/dev/infiniband/uverbsN` is refused (`Operation not permitted`, probably the device cgroup), so `ib_write_bw` stops at "Couldn't get context" |

## Next ideas
- Try another kernel/VM (for example a full Ubuntu VM with the latest `linux-modules-extra` package) and run the two-netns test directly before using containers.
- For real RDMA use HGX/ConnectX; Soft-RoCE does not represent performance or PFC/ECN/DCQCN.
