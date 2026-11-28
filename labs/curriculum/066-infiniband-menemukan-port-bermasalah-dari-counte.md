# UC-066: InfiniBand: menemukan port bermasalah dari counter

| | |
|---|---|
| Level | 3 - Menengah |
| Area | InfiniBand |
| Sumber materi | Day 2 U3 (ibdiagnet counters) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:22, 13.4 s) |

## Tujuan

Menyuntik error pada satu port lalu mendeteksinya dengan perfquery.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `docker exec ncp-ibsim ibsim-cmd PerformanceSet '"leaf01"[1]' PortCounters.SymbolErrorCounter=900`.
2. `perfquery 2 1`: SymbolErrorCounter 900.

## Verifikasi otomatis

```bash
make curriculum ID=66
```

Pemeriksaan:

- counter error terlihat
- port lain bersih

## Pertanyaan dan jawaban

<details><summary>Tindakan di lapangan?</summary>

Bersihkan counter (`ibdiagnet -pc`), tunggu, lihat apakah naik lagi; reseat/ganti kabel atau transceiver lalu ulangi.
</details>
