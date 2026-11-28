# UC-030: Tabel MAC bridge

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U5 (bridge) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:12, 14.7 s) |

## Tujuan

Membaca MAC address yang dipelajari bridge dan port tempat host berada.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=03`, ping host1-host3.
2. `bridge fdb show br br_default` di leaf1: cari MAC host1 di swp8.

## Solusi

```bash
# Konfigurasi dasar: labs/p03-vlans-trunking/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=03
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
```

## Verifikasi otomatis

```bash
make curriculum ID=30
```

Pemeriksaan:

- MAC host1 dipelajari di swp8 VLAN 2

## Pertanyaan dan jawaban

<details><summary>Berapa lama entri MAC bertahan?</summary>

Aging time (default 300 detik) bila tidak ada trafik dari MAC tersebut.
</details>
