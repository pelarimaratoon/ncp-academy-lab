# NVUE, Linux, and FRR equivalents

These equivalents also show what `nv-lite` does behind the scenes (and what real Cumulus does, since Cumulus is also "just Linux + FRR").

| Goal | NVUE (material) | Linux / FRR that nv-lite runs | Verification |
|---|---|---|---|
| Hostname | `nv set system hostname leaf1` | `hostname leaf1` | `hostname` |
| Port up | `nv set interface swp1-2` | `ip link set swp1 up` (a port with no config stays down) | `ip -br link` |
| IP + MTU | `nv set interface swp1 ip address 10.0.0.1/24` / `link mtu 9000` | `ip addr add`, `ip link set mtu` | `ip -br addr` |
| Loopback | `nv set interface lo ip address 172.16.100.1/32` | `ip addr add ... dev lo` | `ip -br addr show lo` |
| VLAN-aware bridge | `nv set bridge domain br_default vlan 10,20` | `ip link add br_default type bridge vlan_filtering 1 vlan_default_pvid 0`, `bridge vlan add ... self` | `bridge vlan show` |
| Access port | `nv set interface swp8 bridge domain br_default access 10` | `ip link set swp8 master br_default`, `bridge vlan add dev swp8 vid 10 pvid untagged` | `bridge vlan show dev swp8` |
| Trunk | `nv set interface swp1-2 bridge domain br_default` | all the domain's VLANs (tagged) + VLAN 1 untagged | `bridge vlan show` |
| STP priority | `nv set bridge domain br_default stp priority 4096` | `ip link add ... stp_state 1 priority 4096` | `bridge link` (state blocking/forwarding) |
| LACP bond | `nv set interface bond56 bond member swp5-6` | `ip link add bond56 type bond mode 802.3ad lacp_rate fast`, `ip link set swp5 master bond56` | `cat /proc/net/bonding/bond56` |
| SVI | `nv set interface vlan10 ip address 172.16.10.252/24` | `ip link add link br_default name vlan10 type vlan id 10` | `ip -br addr show vlan10` |
| VRR | `nv set interface vlan10 ip vrr address 172.16.10.254/24` | macvlan `vlan10-v0` (mode private) with the virtual MAC, `arp_ignore=1` on the SVI | `ip neigh` on the host: MAC = the VRR MAC |
| VRF | `nv set interface vlan10 ip vrf NVIDIA` | `ip link add NVIDIA type vrf table 1001`, `ip link set vlan10 master NVIDIA` | `ip -br link show type vrf` |
| BGP unnumbered | `nv set vrf default router bgp neighbor swp1 remote-as external` | FRR: `neighbor swp1 interface remote-as external` | `vtysh -c "show bgp summary"` |
| Advertise a prefix | `... address-family ipv4-unicast network 172.16.18.0/24` | FRR: `network 172.16.18.0/24` | `vtysh -c "show ip route bgp"` |
| L2 VNI | `nv set bridge domain br_default vlan 10 vni 10` + `nve vxlan source address` | `ip link add vxlan10 type vxlan id 10 local <lo> nolearning`, `master br_default`, `bridge vlan add ... pvid untagged` | `ip -d link show vxlan10` |
| EVPN | `nv set evpn enable on` + `address-family l2vpn-evpn enable on` | FRR: `address-family l2vpn evpn` / `neighbor swp1 activate` / `advertise-all-vni` | `vtysh -c "show evpn vni"`, `show bgp l2vpn evpn` |
| L3 VNI | `nv set vrf NVIDIA evpn vni 4001` | `ip link add vxlan4001 ...` -> bridge `br4001` -> VRF; FRR `vrf NVIDIA / vni 4001`, `router bgp ... vrf NVIDIA` | `vtysh -c "show evpn vni 4001"` |
| Save | `nv config save` | saves the applied config | `nv config show` |

## MLAG (not emulated)

From Unit 8 / Practice 4 of the lab guide, to try on NVIDIA Air or a real switch:

```
nv set interface peerlink bond member swp3-4
nv set mlag mac-address 44:38:39:FF:00:01
nv set mlag backup 192.168.200.4 vrf mgmt
nv set mlag peer-ip linklocal
nv set mlag priority 1000
nv set interface bond1 bond member swp1
nv set interface bond1 bond mlag id 1
```

In nv-lite these commands are loaded with a "not emulated" warning and the MLAG part is ignored.
