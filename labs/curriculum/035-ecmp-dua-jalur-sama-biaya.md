# UC-035: ECMP: dua jalur sama biaya

| | |
|---|---|
| Level | 2 - Dasar |
| Area | BGP |
| Sumber materi | Day 4 U12 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 16.2 s) |

## Tujuan

Melihat rute menuju subnet remote memakai kedua spine.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. `show ip route 172.16.28.0/24`: dua next hop link-local.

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
make curriculum ID=35
```

Pemeriksaan:

- dua next hop via swp1 dan swp2

## Pertanyaan dan jawaban

<details><summary>Apa yang membuat ECMP aktif antar ASN berbeda?</summary>

maximum-paths dan multipath-relax pada BGP; nv-lite merendernya otomatis.
</details>
