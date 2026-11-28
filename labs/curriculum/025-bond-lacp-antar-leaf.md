# UC-025: Bond LACP antar-leaf

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U6 (Bonds) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:11, 12.5 s) |

## Tujuan

Menggabungkan dua link menjadi satu bond 802.3ad dan memverifikasi negosiasi LACP.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=04b`.
2. `cat /proc/net/bonding/bond56`: kedua slave up, Partner Mac Address terisi.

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
make curriculum ID=25
```

Pemeriksaan:

- dua slave swp5 dan swp6
- LACP mempelajari MAC mitra
- trafik lewat bond

## Pertanyaan dan jawaban

<details><summary>Mengapa LACP lebih aman dari mode static?</summary>

Negosiasi mendeteksi salah kabel dan mitra yang tidak mendukung sebelum trafik dikirim.
</details>
