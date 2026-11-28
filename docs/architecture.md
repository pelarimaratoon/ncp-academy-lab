# Architecture and design decisions

## From NCP HGX to a laptop

The NCP HGX H100 cluster has several separate networks (the course outline, Session 1):

| Network | Technology on a real cluster | In this lab |
|---|---|---|
| E-W compute fabric | InfiniBand (rail-optimized fat-tree, SM = UFM) | the `ibsim` + OpenSM simulator (`labs/ib-sim`) |
| Storage fabric | InfiniBand or Ethernet | not simulated separately; the concept is the same as compute |
| N-S in-band | Ethernet, Cumulus Linux switches, BGP unnumbered + EVPN-VXLAN | `bootcamp` (FRR + Linux + nv-lite) |
| Out-of-band mgmt | 1G Ethernet | containerlab's `eth0` |
| Provisioning/control | Base Command Manager, Slurm/K8s | notes only ([study-map.md](study-map.md)) |

## Decisions

### 1. FRR + Linux, not Cumulus VX
Cumulus VX is x86 only and is no longer downloadable as a standalone image, while the target laptop is ARM. Cumulus itself is Linux + FRR, so the BGP/EVPN/bridge/bond/VRR behavior in this lab is the behavior of the same stack. The official FRR image is available multi-arch (including arm64), so there is no x86 emulation.

### 2. One learning CLI: nv-lite
The material and the exam use NVUE syntax. nv-lite translates `nv set` into Linux/FRR so that the configurations in `labs/*/solution/*.nv` use the material's syntax as-is (and you can compare them with NVIDIA Air). Its limits are documented in [nv-lite.md](nv-lite.md).

### 3. eBGP everywhere with BGP unnumbered
The spines share one ASN and every leaf has its own. With no iBGP or route reflector, ECMP comes from `multipath-relax`, and there are no link addresses to manage. A consequence you learn in Practice 05: the spines do not see each other's loopbacks (AS-path loop prevention); that is fine because the spines only provide transit.

### 4. EVPN with locally meaningful VLANs
A VLAN is local to each leaf and the VNI is global (VLAN 10 on leaf1 and VLAN 100 on leaf2 share VNI 10). Routing between VNIs uses an anycast gateway (VRR) and an L3 VNI per tenant VRF (symmetric IRB), so a leaf does not need every subnet.

### 5. Underlay MTU 9216, VXLAN 9166
VXLAN adds 50 bytes; a 9000-byte jumbo host fits with room to spare.

### 6. Containers, not VMs
Four switches + four hosts run in about 120 MiB. The consequence: features that need a special kernel (VRF, rdma_rxe) depend on the Docker VM ([runtime.md](runtime.md)), and `preflight` detects them.

### 7. State-based automatic verification
`validation/verify.py` waits for convergence and then checks facts (BGP sessions Established, two-path ECMP, the VNI learning the remote VTEP, ping across VNIs) rather than just running commands. Every practice has its own set of checks.

## What was deliberately not done
- NVIDIA slides and lab guides are not copied; the guides are written from scratch and only refer to unit numbers.
- PFC/ECN/DLB/RDMA are not claimed as validated. That needs real silicon and NICs (see the "What is NOT validated" section of the README).
- No lab credentials, certificates, or quizzes from the training folder are included.
