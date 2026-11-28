# UC-064: InfiniBand: link putus dan SM mengalihkan rute

| | |
|---|---|
| Level | 3 - Menengah |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 (SM), ibsim |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:21, 34.3 s) |

## Tujuan

Memutus uplink leaf01-spine01 dan melihat SM memprogram ulang LFT.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make uc UC=4 A=break`.
2. Semua tujuan remote kini keluar via port 22.
3. `make uc UC=4 A=restore`.

## Verifikasi otomatis

```bash
make curriculum ID=64
```

Pemeriksaan:

- jalur baru melewati spine02
- port 22 membawa tujuan yang tadinya terbagi

## Pertanyaan dan jawaban

<details><summary>Mengapa perlu sweep ulang?</summary>

SM menghitung ulang routing setelah topologi berubah (di lab ini dipicu SIGHUP).
</details>
