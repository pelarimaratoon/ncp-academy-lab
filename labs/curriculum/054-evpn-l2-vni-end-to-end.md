# UC-054: EVPN L2 VNI end-to-end

| | |
|---|---|
| Level | 3 - Menengah |
| Area | EVPN |
| Sumber materi | Day 4 U15 (EVPN) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:15, 22.5 s) |

## Tujuan

Membangun L2 overlay dengan EVPN dan memeriksa VNI serta VTEP remote.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06`.
2. `show evpn vni` di leaf1: VNI 10 dan 20 dengan satu remote VTEP.
3. Ping host1-host3.

## Solusi

```bash
# Konfigurasi dasar: labs/p06-vxlan-evpn/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=06
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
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
```

## Verifikasi otomatis

```bash
make curriculum ID=54
```

Pemeriksaan:

- VNI 10 L2 ada
- VNI 20 L2 ada
- host1 ke host3 lewat VNI 10

## Pertanyaan dan jawaban

<details><summary>Apa bedanya dengan VXLAN statis?</summary>

VTEP dan MAC diiklankan lewat BGP EVPN (Type-3/Type-2); tidak ada daftar manual dan flood terbatas.
</details>
