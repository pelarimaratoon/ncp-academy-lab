# UC-010: Membaca rute: tabel FRR vs kernel

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Routing |
| Sumber materi | Day 4 U10 (FRR Protocol Stack) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 16.3 s) |

## Tujuan

Memahami bahwa FRR menghitung rute dan memasukkannya ke kernel Linux.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. Di leaf1: `vtysh -c 'show ip route 172.16.28.0/24'` (Known via bgp).
3. `ip route show 172.16.28.0/24` (rute yang sama di kernel, next hop IPv6 link-local).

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
make curriculum ID=10
```

Pemeriksaan:

- FRR mengenal rute BGP
- kernel memakai next hop IPv6 link-local

## Pertanyaan dan jawaban

<details><summary>Siapa yang mengisi tabel rute kernel?</summary>

zebra (bagian FRR) memasang rute terbaik dari protokol ke kernel lewat netlink.
</details>
