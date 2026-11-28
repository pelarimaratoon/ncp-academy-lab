# Runtime: Docker Desktop, the kernel, and VRF

Every lab node is a Linux container, so the **container VM's kernel** decides which features are available. `make preflight` tests it by creating each interface type in a throwaway container.

## Test results on Docker Desktop (Apple M5, kernel 7.0.14-linuxkit)

| Kernel feature | Result | Used by |
|---|---|---|
| veth, VLAN-aware bridge, per-port VLANs, kernel STP | present | all practices |
| SVI (802.1Q on a bridge), macvlan (VRR) | present | 04, 07 |
| 802.3ad bond (LACP), LACP negotiation between bonds | present | 04b |
| VXLAN (per-VNI and single-device `external vnifilter`) | present | 06 |
| **VRF (`ip link add ... type vrf`)** | **absent** (`Unknown device type`) | Unit 9 (VRF), Practice 07 (L3 VNI) |
| Soft-RoCE (`rdma_rxe`) | absent | the RDMA lab (experimental) |

As a result, Practices 01-06 and the InfiniBand simulator run fully on Docker Desktop, while Practice 07 does not. `nv config apply` refuses a configuration with a VRF and prints a message that explains why, instead of failing silently.

## Runtime comparison (real test results, Apple M5)

| Runtime | Kernel | Practice 01-06 + ib | Practice 07 (VRF) | Soft-RoCE |
|---|---|---|---|---|
| Docker Desktop 29.9 | 7.0.14-linuxkit | pass | refused (no VRF) | no module |
| **OrbStack** (recommended) | 7.2.12-orbstack | pass | **pass, no extra steps** | device created; `uverbs` refused |
| Colima (Ubuntu 6.8) | 6.8.0-117-generic | pass | pass after `modprobe vrf` | device created; data transfer fails |

License: OrbStack is free for personal use (check the terms for office use); Colima is MIT licensed.
Installing OrbStack: `brew install --cask orbstack`, open the app once, then `export DOCKER_CONTEXT=orbstack`.

## Enabling Practice 07 on Colima (tested)

This needs a VM with a full Linux kernel. The sequence below was tested on an Apple M5 (2026-11-27), side by side with Docker Desktop:

```bash
brew install colima
colima start ncp --cpu 4 --memory 6 --disk 30 --vm-type vz --runtime docker
# The Ubuntu kernel loads VRF and Soft-RoCE from the extra modules package:
colima ssh -p ncp -- sudo apt-get install -y linux-modules-extra-$(colima ssh -p ncp -- uname -r)
colima ssh -p ncp -- sudo modprobe vrf rdma_rxe
export DOCKER_CONTEXT=colima-ncp     # every `make` uses this context
make build && make preflight          # vrf, vxlan-l3vni, rdma-rxe must be OK
make up && make solve P=07 && make verify P=07
```

Notes: the `vrf` module is in `linux-modules-extra` and is not loaded automatically; after the VM restarts, run `modprobe vrf` again (or add it to `/etc/modules-load.d/`). The images must be rebuilt because Colima has its own Docker daemon, and the first pull (containerlab, a few hundred MB) can take a while.
Result: Practices 01-07 and the InfiniBand simulator all pass on Colima.

## Why containerlab runs inside a container

`scripts/clab.sh` uses the official `ghcr.io/srl-labs/clab` image (multi-arch) with access to the Docker socket, so on macOS only Docker needs to be installed. The message `failed to create hosts file: open /etc/hosts: permission denied` during deploy/destroy is harmless: it is only about adding the node names to `/etc/hosts`. Access the nodes with `make shell N=<node>`.

## Size

One bootcamp lab (4 switches + 4 hosts) uses about 120 MiB of RAM (measured with `docker stats`). The switch and host images are 336 MB each (sharing a 309 MB FRR layer).
