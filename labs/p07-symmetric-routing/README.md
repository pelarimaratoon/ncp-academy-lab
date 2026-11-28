# Practice 07: Symmetric routing with an L3 VNI

**Material:** Day 4 Units 9, 16, and 17, lab guide Practice 7.

> **Cannot run on Docker Desktop**: the VM kernel has no VRF, and `make solve P=07` refuses with a message that explains why. This practice **has been tested working** on Colima (an Ubuntu 6.8 kernel plus the `vrf` module); the steps are in [docs/runtime.md](../../docs/runtime.md).

> **Important:** EVPN learns host IPs from their ARP. Before a cross-subnet ping, make the hosts "talk" first (`ping` their gateway); otherwise the leaf has no /32 route for that host in the VRF yet and the first ping fails.

## Concept
The VTEP is an anycast gateway (VRR). With symmetric routing, the ingress and egress leaves both route, and inter-subnet traffic uses one transit VNI per tenant (L3 VNI 4001 in the VRF `NVIDIA`).

## Tasks (continuing Practice 06)
Leaf1:
```
nv set router vrr enable on
nv set interface vlan10 ip address 172.16.10.252/24
nv set interface vlan10 ip vrr address 172.16.10.254/24
nv set interface vlan10 ip vrr mac-address 00:00:00:00:00:0A
nv set interface vlan10 ip vrr state up
nv set interface vlan10 ip vrf NVIDIA
nv set vrf NVIDIA evpn vni 4001
nv config apply
```
Leaf2 uses `vlan200` (.253, VRR .254, MAC ...:0B), with the same VRF and L3 VNI. Test: host1 -> host4 (172.16.20.29), `traceroute` (two gateway hops), `vtysh -c "show evpn vni"`, and `vtysh -c "show ip route vrf NVIDIA"`.

<details><summary>Questions</summary>

- *Why does the subnet 172.16.10.0/24 only appear in the route table after the SVI is put in the VRF?* Before that the SVI was in the default (global) route table; tenant routes must be in their VRF.
- *Which route type carries host IPs for routing?* Type-2, which carries the MAC and IP (the host /32 enters the VRF), plus Type-5 for prefixes.
</details>
