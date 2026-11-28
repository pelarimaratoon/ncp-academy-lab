# UC-060: Rail fabric: BGP dan BFD siap

| | |
|---|---|
| Level | 3 - Menengah |
| Area | AI fabric |
| Sumber materi | Day 1 U2 (rail-optimized), Day 2 U2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:23, 0.2 s) |

## Tujuan

Memastikan underlay rail-optimized (4 leaf rail, 2 spine) naik penuh.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make uc UC=1 A=up` dan tunggu ~20 detik.
2. Setiap leaf: 2 peer; spine: 4 peer; BFD up.

## Verifikasi otomatis

```bash
make curriculum ID=60
```

Pemeriksaan:

- leaf1: 2 uplink Established
- spine1: 4 peer Established
- BFD up

## Pertanyaan dan jawaban

<details><summary>Mengapa 4 leaf rail, bukan 2?</summary>

Satu leaf per rail: NIC ke-N tiap server selalu ke leaf N sehingga trafik rail-aligned lokal ke satu leaf.
</details>
