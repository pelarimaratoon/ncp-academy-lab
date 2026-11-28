# UC-006: MTU dan ping jumbo dengan DF

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 3 U4 (link mtu) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 2.3 s) |

## Tujuan

Membuktikan batas MTU dengan ping tanpa fragmentasi.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=02` (swp1 bermtu 9000).
2. `ping -M do -s 8972 172.16.13.3` berhasil.
3. `ping -M do -s 8973 172.16.13.3` gagal (message too long).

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
make curriculum ID=6
```

Pemeriksaan:

- 8972+28=9000 byte lolos
- 8973 melewati MTU 9000 dan ditolak

## Pertanyaan dan jawaban

<details><summary>Dari mana angka 28?</summary>

Header IP 20 byte + ICMP 8 byte; payload ping + 28 = ukuran paket IP.
</details>
