# UC-026: Failover anggota bond

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U6 (Bonds) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:11, 17.5 s) |

## Tujuan

Mematikan satu link bond dan memastikan trafik tidak terputus.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=04b`.
2. Matikan swp5 di leaf1: `ip link set swp5 down`.
3. Ping host1-host3 tetap berhasil lewat swp6.

## Solusi

```bash
# Konfigurasi dasar: labs/p04b-bond-lacp/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=04b
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface bond56 bond member swp5-6
nv set interface bond56 bond mode lacp
nv set interface bond56 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
```

## Verifikasi otomatis

```bash
make curriculum ID=26
```

Pemeriksaan:

- ping tetap lolos dengan satu link

## Pertanyaan dan jawaban

<details><summary>Berapa bandwidth bond setelah satu anggota mati?</summary>

Setengahnya, tetapi koneksi tetap hidup; hash layer3+4 memindahkan aliran ke anggota yang tersisa.
</details>
