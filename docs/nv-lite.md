# nv-lite: apa ini dan apa batasannya

`nv-lite` (di dalam image switch: perintah `nv` dan `nvl`) adalah penerjemah kecil dari sintaks NVUE ke **iproute2 + FRR**. Tujuannya agar perintah dari materi (`nv set ...`, `nv config diff/apply/save`) bisa diketik di lab lokal. Ini **bukan NVUE asli** dan bukan Cumulus Linux.

## Perintah yang didukung

Grammar-nya (`images/cumulus-lite/nvlite/schema.py`) mencakup semua perintah `nv set/unset` yang muncul di unit Day 3-4 dan lab guide:

| Area | Contoh |
|---|---|
| system | `system hostname` |
| interface | `interface swp1-2`, `link state/mtu`, `ip address`, `ip vrf`, `ip vrr address/mac-address/state`, `bond member/mode/lacp-rate`, `bridge domain br_default access/vlan/untagged` |
| bridge | `bridge domain br_default vlan 10,20`, `vlan 10 vni 10`, `stp priority`, `flooding head-end-replication` |
| VXLAN/EVPN | `nve vxlan source address`, `nve vxlan mac-learning`, `evpn enable on`, `vrf NAME evpn vni N` |
| BGP | `router bgp autonomous-system/router-id`, `vrf default router bgp neighbor X remote-as/peer-group/address-family`, `peer-group`, `address-family ipv4-unicast network/redistribute`, `address-family l2vpn-evpn enable` |
| QoS (ECN) | `qos congestion-control ecn on`, `min-threshold`, `max-threshold`, `probability`; ekstensi lab `interface swpN qos shaper rate <Mbit>` (bottleneck). Dirender menjadi `tc htb` + `tc red ecn`. `qos roce`/`qos pfc` diterima dan dicatat tetapi **PFC tidak ditegakkan** (veth tidak punya DCB). Lihat dengan `nv show qos` |
| config | `nv config diff [rev rev]`, `apply [empty|startup|rev]`, `save`, `show`, `history`, `patch FILE`, `replace FILE`, `detach` |

Tambahkan `-h` di akhir perintah `nv set ...` untuk melihat token yang valid pada posisi itu. Perintah di luar grammar ditolak dengan daftar pilihan yang valid, jadi salah ketik tidak diam-diam "berhasil".

`nv show ...` tidak meniru format NVUE: nv-lite menjalankan perintah Linux/FRR yang setara dan menampilkan baris `# nv-lite shows the output of: ...` agar Anda tahu alat aslinya (`ip`, `bridge`, `vtysh`).

Helper khusus lab (`nvl`): `nvl load FILE.nv [--apply]` (memuat file berisi baris `nv set/unset`, persis seperti di `labs/*/solution/`), `nvl reset` (kondisi pabrik), `nvl boot`.

## Perbedaan penting dengan NVUE/Cumulus asli

| Topik | Cumulus asli | nv-lite | Alasan |
|---|---|---|---|
| Cara apply | diff minimal, hampir tanpa gangguan | hapus semua objek yang dikelola lalu bangun ulang; BGP flap singkat | deterministik, kode sederhana |
| VXLAN | satu device `vxlan48` (SVD) | satu device per VNI (`vxlan10`, `vxlan4001`); L3 VNI lewat `br<VNI>` | model tradisional didukung FRR dan sudah teruji di sini |
| STP | mstpd (RSTP), port VXLAN di luar STP | STP kernel (802.1D, timer dipercepat); **dimatikan jika ada VNI** | `mstpd` tidak ada di Alpine; STP kernel memblokir port VXLAN |
| BGP policy | `ebgp-requires-policy` sudah longgar | `no bgp ebgp-requires-policy`, `maximum-paths 64`, `multipath-relax` dirender otomatis | agar eBGP bertukar rute tanpa route-map |
| MLAG | clagd + ASIC | tidak diemulasi: peringatan, bond dibuat sebagai LACP biasa | tidak ada di FRR/Linux |
| Port | swp fisik | veth; `link speed/breakout/auto-negotiate` diterima tapi tidak berefek | container |
| VRF | vrf device | sama, tetapi butuh kernel dengan VRF (lihat runtime.md) | |
| mgmt VRF | ada | tidak ada; `eth0` milik containerlab | |

Fitur yang tidak ada: MLAG, bridge domain selain `br_default`, route-map/prefix-list, OSPF, PTP, NVUE REST API (Practice 8 di lab guide 82 halaman), `net show` (NCLU).

## Status dan file

- State: `/var/lib/nvlite/` (pending, applied, startup, revisi). Hilang saat `make down`; `nv config save` bertahan selama container hidup.
- FRR: `/etc/frr/frr.conf` dirender dan dimuat dengan `vtysh -f` (BGP lama dihapus lebih dulu).
- Unit test: `make test` (23 kasus, tanpa Docker).
