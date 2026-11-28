# UC-023: STP: menentukan root bridge

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U7 (STP) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:11, 11.3 s) |

## Tujuan

Menjadikan spine3 root bridge dengan priority rendah.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=03` (spine3 priority 4096).
2. Di spine3: bandingkan `root_id` dan `bridge_id` di `/sys/class/net/br_default/bridge/`.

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
make curriculum ID=23
```

Pemeriksaan:

- spine3 adalah root bridge

## Pertanyaan dan jawaban

<details><summary>Bagaimana root dipilih?</summary>

Bridge ID terendah (priority lalu MAC) menang; priority diatur kelipatan 4096.
</details>
