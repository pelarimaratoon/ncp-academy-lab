# UC-005: Alamat IP, loopback, dan ping

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 3 U4 (Interface Configuration) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 2.2 s) |

## Tujuan

Memberi alamat pada loopback dan link routed, lalu menguji dengan ping.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=02`.
2. Di leaf1: `ip -br addr` (lo 172.16.100.1/32, swp1 172.16.13.1/24).
3. `ping -c2 172.16.13.3` ke spine3.

## Solusi

```bash
# Konfigurasi dasar: labs/p02-basic-switch/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=02
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1 ip address 172.16.13.1/24
nv set interface swp2 ip address 172.16.14.1/24
nv set interface swp1 link mtu 9000
```

## Verifikasi otomatis

```bash
make curriculum ID=5
```

Pemeriksaan:

- loopback terkonfigurasi
- leaf1 mencapai spine3

## Pertanyaan dan jawaban

<details><summary>Mengapa loopback memakai /32?</summary>

Satu alamat host stabil untuk router-id dan sumber VTEP yang tidak bergantung pada status satu link.
</details>
