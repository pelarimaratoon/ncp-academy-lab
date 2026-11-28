# Practice 04: SVI and VRR (anycast gateway)

**Material:** Day 3 Unit 8 (the VRR part), Day 4 Unit 9. In the lab guide this practice uses MLAG; MLAG is not emulated, so the focus here is on **VRR**.

## Tasks
Add this to the Practice 03 configuration on leaf1 (leaf2 uses .253):
```
nv set router vrr enable on
nv set interface vlan2 ip address 172.16.2.252/24
nv set interface vlan2 ip vrr address 172.16.2.254/24
nv set interface vlan2 ip vrr mac-address 00:00:5e:00:01:02
nv set interface vlan2 ip vrr state up
# repeat for vlan3 (.252, VRR .254, MAC ...:03)
nv config apply
```
The hosts get gateway .254: `./scripts/lab.sh hosts 04`.

Test from host1: `ping 172.16.2.254`, then `ip neigh show 172.16.2.254` (the MAC must be the VRR MAC), and `ping 172.16.3.2` (across VLANs, routed by the leaf).

Check the result: `make solve P=04`, `make verify P=04`.

<details><summary>Questions</summary>

- *Why may both leaves have the same virtual IP and MAC?* VRR is an active-active gateway: each leaf answers ARP for .254 with the same MAC; the host does not care which leaf answered.
- *Why does each leaf's SVI still have a unique address (.252/.253)?* For that leaf's own communication and routing, and as the source of routed packets.
- *What does nv-lite do?* It creates a macvlan `vlan2-v0` (private mode) with the virtual MAC and sets `arp_ignore=1` on the SVI.
</details>
