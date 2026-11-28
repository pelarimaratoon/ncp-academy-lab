# UC-083: Route Type-5 dan advertise prefix tenant

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | EVPN |
| Sumber materi | Day 4 U16 |
| Jenis | RUN-VRF, butuh kernel dengan VRF (OrbStack/Colima) |
| Estimasi | 40 menit |
| Status uji | dilewati: butuh kernel dengan VRF (bukan Docker Desktop) |

## Tujuan

Mengiklankan prefix tenant (bukan hanya host /32) lewat EVPN Type-5.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Mulai dari P07; tambahkan `redistribute connected` pada VRF NVIDIA.
2. `show bgp l2vpn evpn route type prefix`.

## Solusi

```bash
# Konfigurasi dasar: labs/p07-symmetric-routing/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=07
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set router vrr enable on
nv set interface vlan10 ip address 172.16.10.252/24
nv set interface vlan10 ip vrr address 172.16.10.254/24
nv set interface vlan10 ip vrr mac-address 00:00:00:00:00:0A
nv set interface vlan10 ip vrr state up
nv set interface vlan10 ip vrf NVIDIA
nv set vrf NVIDIA evpn vni 4001

# --- leaf1 ---
nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on

# --- leaf2 ---
nv set vrf NVIDIA router bgp address-family ipv4-unicast redistribute connected enable on
```

## Verifikasi otomatis

```bash
make curriculum ID=83
```

Pemeriksaan:

- route Type-5 tampil

## Pertanyaan dan jawaban

<details><summary>Kapan Type-5 diperlukan?</summary>

Untuk subnet di balik router/VRF atau default route eksternal, yang tidak dipelajari lewat MAC/IP Type-2.
</details>
