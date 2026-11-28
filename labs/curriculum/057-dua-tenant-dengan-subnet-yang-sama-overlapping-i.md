# UC-057: Dua tenant dengan subnet yang sama (overlapping IP)

| | |
|---|---|
| Level | 3 - Menengah |
| Area | Multi-tenant |
| Sumber materi | Day 1 U2 (multi-tenancy), Day 4 U15 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:16, 30.6 s) |

## Tujuan

Memisahkan dua tenant dengan VNI berbeda walau memakai 192.168.1.0/24 yang sama.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make uc UC=2 A=up` (atau jalankan verifikasi di bawah).
2. host1/host3 = tenant A (VNI 5100), host2/host4 = tenant B (VNI 5200).
3. host1 tidak mencapai host4 padahal satu subnet.

## Solusi

```bash
# Konfigurasi dasar: labs/uc2-tenancy/solution/<node>.nv (contoh leaf1). Terapkan: make uc UC=2 A=up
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
nv set interface swp8 bridge domain br_default access 100
nv set interface swp9 bridge domain br_default access 200
nv set bridge domain br_default vlan 100,200
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 100 vni 5100
nv set bridge domain br_default vlan 200 vni 5200
```

## Verifikasi otomatis

```bash
make curriculum ID=57
```

Pemeriksaan:

- tenant A saling terjangkau
- tenant B saling terjangkau
- isolasi antar-tenant

## Pertanyaan dan jawaban

<details><summary>Mengapa ARP tidak bocor antar-tenant?</summary>

Broadcast dibatasi domain VNI; VNI berbeda berarti domain L2 berbeda.
</details>
