# UC-053: VXLAN statis dengan head-end replication

| | |
|---|---|
| Level | 3 - Menengah |
| Area | VXLAN |
| Sumber materi | Day 4 U14 (VXLAN) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:15, 23.2 s) |

## Tujuan

Menyambung L2 antar-leaf dengan VXLAN tanpa EVPN: daftar VTEP ditulis manual dan MAC dipelajari lewat data plane.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Mulai dari underlay P05 (loopback saling terjangkau).
2. Hapus L3 di swp8; swp8 access VLAN 10; VLAN 10 -> VNI 10.
3. `nve vxlan source address <loopback>`, `nve vxlan mac-learning on`, `flooding head-end-replication <loopback peer>`.
4. host1 dan host3 satu subnet 10.10.10.0/24: ping.

## Solusi

```bash
# Konfigurasi dasar: labs/p05-bgp-unnumbered/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=05
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 172.16.18.1/24
nv set interface swp9 ip address 172.16.19.1/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.18.0/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.19.0/24

# --- leaf1 ---
nv unset interface swp8
nv unset interface swp9
nv set interface swp8 bridge domain br_default access 10
nv set bridge domain br_default vlan 10
nv set nve vxlan source address 172.16.100.1
nv set nve vxlan mac-learning on
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.2

# --- leaf2 ---
nv unset interface swp8
nv unset interface swp9
nv set interface swp8 bridge domain br_default access 10
nv set bridge domain br_default vlan 10
nv set nve vxlan source address 172.16.100.2
nv set nve vxlan mac-learning on
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 10 vni 10 flooding head-end-replication 172.16.100.1

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 10.10.10.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host3 (host) ---
ip addr flush dev eth2
ip addr add 10.10.10.3/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Verifikasi otomatis

```bash
make curriculum ID=53
```

Pemeriksaan:

- ping lintas VXLAN statis
- entri flood ke VTEP leaf2

## Pertanyaan dan jawaban

<details><summary>Kelemahan VXLAN statis?</summary>

Daftar VTEP manual (tidak skala) dan flood-and-learn; EVPN menggantinya dengan control plane BGP.
</details>
