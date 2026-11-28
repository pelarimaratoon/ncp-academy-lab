# UC-078: Kegagalan satu leaf rail: blast radius per rail

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | AI fabric |
| Sumber materi | UC1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:24, 10.4 s) |

## Tujuan

Mematikan seluruh port server pada leaf2 dan melihat hanya rail 2 yang terdampak.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Di leaf2: matikan swp1-4 (port server).
2. Rail 1 tetap berjalan; NIC rail 2 tidak terjangkau.

## Verifikasi otomatis

```bash
make curriculum ID=78
```

Pemeriksaan:

- rail 1 tidak terpengaruh
- NIC rail 2 gpu2 tidak terjangkau

## Pertanyaan dan jawaban

<details><summary>Keuntungan rail-optimized terhadap kegagalan?</summary>

Kegagalan satu leaf hanya menurunkan 1/8 bandwidth tiap server (satu rail), bukan memutus server.
</details>
