# Practice 07: Symmetric routing dengan L3 VNI

**Materi:** Day 4 Unit 9, 16, 17, lab guide Practice 7.

> **Tidak dapat dijalankan di Docker Desktop**: kernel VM tidak punya VRF, dan `make solve P=07` menolak dengan pesan yang menjelaskan sebabnya. Praktik ini **sudah diuji berjalan** di Colima (kernel Ubuntu 6.8 + modul `vrf`); langkahnya ada di [docs/runtime.md](../../docs/runtime.md).

> **Penting:** EVPN mempelajari IP host dari ARP-nya. Sebelum ping lintas-subnet, buat host "bicara" dulu (`ping` gateway-nya), kalau tidak leaf belum punya rute /32 host itu di VRF dan ping pertama gagal.

## Konsep
VTEP menjadi anycast gateway (VRR). Pada routing simetris, leaf ingress dan egress sama-sama melakukan routing, dan trafik antar-subnet memakai satu VNI transit per tenant (L3 VNI 4001 di VRF `NVIDIA`).

## Tugas (lanjutan Practice 06)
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
Leaf2 memakai `vlan200` (.253, VRR .254, MAC ...:0B), VRF dan L3 VNI yang sama. Uji: host1 -> host4 (172.16.20.29), `traceroute` (dua hop gateway), `vtysh -c "show evpn vni"`, `vtysh -c "show ip route vrf NVIDIA"`.

<details><summary>Pertanyaan</summary>

- *Mengapa subnet 172.16.10.0/24 baru muncul di tabel rute setelah SVI dimasukkan ke VRF?* Sebelumnya SVI ada di tabel rute default (global); rute tenant harus berada di VRF-nya.
- *Route type apa yang membawa IP host untuk routing?* Type-2 yang membawa MAC dan IP (host /32 masuk ke VRF), ditambah Type-5 untuk prefix.
</details>
