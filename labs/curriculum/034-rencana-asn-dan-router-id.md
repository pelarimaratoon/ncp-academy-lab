# UC-034: Rencana ASN dan router-id

| | |
|---|---|
| Level | 2 - Dasar |
| Area | BGP |
| Sumber materi | Day 4 U12 (BGP in the Data Center) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 16.4 s) |

## Tujuan

Memverifikasi rencana ASN: spine berbagi ASN, tiap leaf punya ASN sendiri.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. `show bgp summary` di leaf1 (AS 65101) dan spine3 (AS 65100).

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
```

## Verifikasi otomatis

```bash
make curriculum ID=34
```

Pemeriksaan:

- leaf1 AS 65101
- spine3 AS 65100
- router-id = loopback

## Pertanyaan dan jawaban

<details><summary>Mengapa ASN leaf harus unik pada desain eBGP everywhere?</summary>

Agar AS-path loop prevention tidak membuang rute antar-leaf dan peering berstatus eksternal.
</details>
