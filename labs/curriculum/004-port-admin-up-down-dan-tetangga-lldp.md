# UC-004: Port admin up/down dan tetangga LLDP

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 3 U4 (Interface), Day 3 U2 (LLDP) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 6.4 s) |

## Tujuan

Mengaktifkan port, melihat tetangga LLDP, dan mematikan port secara administratif.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Mulai dari kondisi praktik 01 (`make solve P=01`).
2. `lldpctl | head -30` di leaf1: cari SysName spine3 dan spine4.
3. `nv set interface swp5 link state down; nv config apply`, lalu `ip -br link show swp5`.

## Solusi

```bash
# Konfigurasi dasar: labs/p01-first-steps/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=01
nv set system hostname leaf1
nv set interface swp1,swp2,swp5,swp6,swp8,swp9
```

## Verifikasi otomatis

```bash
make curriculum ID=4
```

Pemeriksaan:

- LLDP melihat spine3 di leaf1
- swp5 admin down

## Pertanyaan dan jawaban

<details><summary>Mengapa LLDP berguna sebelum konfigurasi L3?</summary>

Memverifikasi kabel fisik sesuai rencana (siapa tetangga di port mana) sebelum menyalahkan protokol.
</details>
