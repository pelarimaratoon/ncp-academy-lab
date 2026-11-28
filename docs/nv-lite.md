# nv-lite: what it is and what its limits are

`nv-lite` (inside the switch image: the `nv` and `nvl` commands) is a small translator from NVUE syntax to **iproute2 + FRR**. Its goal is to let the commands from the material (`nv set ...`, `nv config diff/apply/save`) be typed in a local lab. It is **not real NVUE** and not Cumulus Linux.

## Supported commands

Its grammar (`images/cumulus-lite/nvlite/schema.py`) covers every `nv set/unset` command that appears in the Day 3-4 units and the lab guide:

| Area | Examples |
|---|---|
| system | `system hostname` |
| interface | `interface swp1-2`, `link state/mtu`, `ip address`, `ip vrf`, `ip vrr address/mac-address/state`, `bond member/mode/lacp-rate`, `bridge domain br_default access/vlan/untagged` |
| bridge | `bridge domain br_default vlan 10,20`, `vlan 10 vni 10`, `stp priority`, `flooding head-end-replication` |
| VXLAN/EVPN | `nve vxlan source address`, `nve vxlan mac-learning`, `evpn enable on`, `vrf NAME evpn vni N` |
| BGP | `router bgp autonomous-system/router-id`, `vrf default router bgp neighbor X remote-as/peer-group/address-family`, `peer-group`, `address-family ipv4-unicast network/redistribute`, `address-family l2vpn-evpn enable` |
| QoS (ECN) | `qos congestion-control ecn on`, `min-threshold`, `max-threshold`, `probability`; the lab extension `interface swpN qos shaper rate <Mbit>` (a bottleneck). It is rendered as `tc htb` + `tc red ecn`. `qos roce`/`qos pfc` are accepted and recorded but **PFC is not enforced** (veth has no DCB). See it with `nv show qos` |
| config | `nv config diff [rev rev]`, `apply [empty|startup|rev]`, `save`, `show`, `history`, `patch FILE`, `replace FILE`, `detach` |

Add `-h` at the end of an `nv set ...` command to see the valid tokens at that position. Commands outside the grammar are rejected with a list of the valid choices, so a typo never silently "succeeds".

`nv show ...` does not imitate the NVUE format: nv-lite runs the equivalent Linux/FRR command and prints a `# nv-lite shows the output of: ...` line so you know the real tool (`ip`, `bridge`, `vtysh`).

Lab-specific helpers (`nvl`): `nvl load FILE.nv [--apply]` (loads a file of `nv set/unset` lines, exactly like those in `labs/*/solution/`), `nvl reset` (factory state), and `nvl boot`.

## Important differences from real NVUE/Cumulus

| Topic | Real Cumulus | nv-lite | Reason |
|---|---|---|---|
| How apply works | a minimal diff, almost no disruption | removes every managed object and rebuilds it; BGP flaps briefly | deterministic, simple code |
| VXLAN | one `vxlan48` device (SVD) | one device per VNI (`vxlan10`, `vxlan4001`); the L3 VNI through `br<VNI>` | the traditional model is supported by FRR and tested here |
| STP | mstpd (RSTP), VXLAN ports outside STP | kernel STP (802.1D, sped-up timers); **turned off when there is a VNI** | `mstpd` is not on Alpine; kernel STP would block the VXLAN ports |
| BGP policy | `ebgp-requires-policy` is already relaxed | `no bgp ebgp-requires-policy`, `maximum-paths 64`, and `multipath-relax` are rendered automatically | so eBGP exchanges routes without a route-map |
| MLAG | clagd + ASIC | not emulated: a warning, and the bond is created as a plain LACP bond | not available in FRR/Linux |
| Ports | physical swp | veth; `link speed/breakout/auto-negotiate` are accepted but have no effect | containers |
| VRF | a vrf device | the same, but it needs a kernel with VRF (see runtime.md) | |
| mgmt VRF | present | absent; `eth0` belongs to containerlab | |

Missing features: MLAG, bridge domains other than `br_default`, route-map/prefix-list, OSPF, PTP, the NVUE REST API (Practice 8 in the 82-page lab guide), and `net show` (NCLU).

## State and files

- State: `/var/lib/nvlite/` (pending, applied, startup, revisions). It is lost on `make down`; `nv config save` survives as long as the container lives.
- FRR: `/etc/frr/frr.conf` is rendered and loaded with `vtysh -f` (the old BGP is removed first).
- Unit tests: `make test` (no Docker needed).
