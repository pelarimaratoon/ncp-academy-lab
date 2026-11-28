# UC-024: STP: port blocking memutus loop

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U7 (STP) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:11, 14.6 s) |

## Tujuan

Membuktikan bahwa topologi cincin L2 aman karena ada port yang diblokir.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=03`.
2. Hitung port `state blocking` di semua switch: `bridge link show`.
3. Ping host1 ke host3 tetap berhasil.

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
make curriculum ID=24
```

Pemeriksaan:

- minimal satu port blocking
- trafik tetap mengalir tanpa badai broadcast

## Pertanyaan dan jawaban

<details><summary>Apa risiko loop L2 tanpa STP?</summary>

Broadcast storm: frame berputar tanpa TTL sehingga CPU/link jenuh dalam hitungan detik.
</details>
