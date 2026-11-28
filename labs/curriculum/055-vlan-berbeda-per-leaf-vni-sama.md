# UC-055: VLAN berbeda per leaf, VNI sama

| | |
|---|---|
| Level | 3 - Menengah |
| Area | EVPN |
| Sumber materi | Day 4 lab guide P6 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:15, 21.5 s) |

## Tujuan

Menunjukkan bahwa VLAN bersifat lokal dan VNI yang global.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06`.
2. leaf1: VNI 10 = VLAN 10; leaf2: VNI 10 = VLAN 100.
3. Bandingkan `bridge vlan show dev vxlan10` di kedua leaf (PVID VLAN pada port VXLAN).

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
make curriculum ID=55
```

Pemeriksaan:

- leaf1: vxlan10 (VNI 10) memetakan VLAN 10
- leaf2: vxlan10 (VNI 10) memetakan VLAN 100

## Pertanyaan dan jawaban

<details><summary>Mengapa ini berguna di operasi?</summary>

Tiap rak/leaf dapat memakai VLAN ID sendiri tanpa tabrakan; yang harus konsisten hanya VNI.
</details>
