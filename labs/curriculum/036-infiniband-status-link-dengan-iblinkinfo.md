# UC-036: InfiniBand: status link dengan iblinkinfo

| | |
|---|---|
| Level | 2 - Dasar |
| Area | InfiniBand |
| Sumber materi | Day 2 hands-on P2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Membaca status fisik dan logis seluruh link fabric.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `iblinkinfo | head -20`.
2. Hitung link Active.

## Verifikasi otomatis

```bash
make curriculum ID=36
```

Pemeriksaan:

- puluhan link Active
- state fisik LinkUp

## Pertanyaan dan jawaban

<details><summary>Apa arti Active/LinkUp?</summary>

Logical state Active (SM sudah mengonfigurasi port) dan physical state LinkUp (sinyal normal).
</details>
