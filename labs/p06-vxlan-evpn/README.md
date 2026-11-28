# Practice 06: VXLAN dengan EVPN (L2 VNI)

**Materi:** Day 4 Unit 14-15, lab guide Practice 6. VNI 10 menyambung **VLAN 10 di leaf1** dengan **VLAN 100 di leaf2**; VNI 20 menyambung VLAN 20 dan VLAN 200 (VLAN hanya bermakna lokal, VNI yang global).

## Tugas (lanjutan konfigurasi BGP Practice 05; port host menjadi access port)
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
Leaf2 memakai VLAN 100/200 dan source 172.16.100.2. Spine hanya perlu EVPN aktif di BGP (menerusan rute). Host: `./scripts/lab.sh hosts 06` (satu subnet per VNI).

Periksa: `vtysh -c "show evpn vni"`, `vtysh -c "show bgp l2vpn evpn route"`, `bridge fdb show br br_default | grep -E "vxlan|extern"`, `ip -d link show vxlan10`. Ping host1 -> host3 (172.16.10.28) tanpa hop L3.

Cek hasil: `make solve P=06`, `make verify P=06`.

<details><summary>Pertanyaan</summary>

- *Route type apa yang membawa MAC host?* Type-2 (MAC/IP). Daftar VTEP untuk flooding BUM dibawa Type-3 (inclusive multicast), hasilnya entri `00:00:00:00:00:00 dst <VTEP>` di fdb (head-end replication).
- *Mengapa VTEP memakai loopback sebagai source?* Alamat stabil yang dijangkau lewat BGP underlay dan tidak bergantung pada satu link.
- *Perbedaan dengan Cumulus asli:* nv-lite membuat satu device `vxlanNN` per VNI, sedangkan Cumulus memakai satu `vxlan48`.
</details>
