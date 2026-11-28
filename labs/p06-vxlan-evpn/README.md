# Practice 06: VXLAN with EVPN (L2 VNI)

**Material:** Day 4 Units 14-15, lab guide Practice 6. VNI 10 connects **VLAN 10 on leaf1** with **VLAN 100 on leaf2**; VNI 20 connects VLAN 20 and VLAN 200 (a VLAN is only locally meaningful, the VNI is global).

## Tasks (continuing the Practice 05 BGP configuration; the host ports become access ports)
Leaf1:
```
nv unset interface swp8
nv unset interface swp9
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv config apply
```
Leaf2 uses VLANs 100/200 and source 172.16.100.2. The spines only need EVPN enabled in BGP (they relay the routes). Hosts: `./scripts/lab.sh hosts 06` (one subnet per VNI).

Check: `vtysh -c "show evpn vni"`, `vtysh -c "show bgp l2vpn evpn route"`, `bridge fdb show br br_default | grep -E "vxlan|extern"`, `ip -d link show vxlan10`. Ping host1 -> host3 (172.16.10.28) with no L3 hop.

Check the result: `make solve P=06`, `make verify P=06`.

<details><summary>Questions</summary>

- *Which route type carries a host's MAC?* Type-2 (MAC/IP). The list of VTEPs for BUM flooding is carried by Type-3 (inclusive multicast), which results in `00:00:00:00:00:00 dst <VTEP>` entries in the fdb (head-end replication).
- *Why does the VTEP use the loopback as its source?* It is a stable address that is reached through the BGP underlay and does not depend on any one link.
- *Difference from real Cumulus:* nv-lite creates one `vxlanNN` device per VNI, whereas Cumulus uses a single `vxlan48`.
</details>
