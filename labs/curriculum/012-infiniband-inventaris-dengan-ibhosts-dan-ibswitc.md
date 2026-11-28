# UC-012: InfiniBand: inventaris dengan ibhosts dan ibswitches

| | |
|---|---|
| Level | 1 - Pemula |
| Area | InfiniBand |
| Sumber materi | Day 2 hands-on P1-P2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Mendaftar semua HCA dan switch dalam subnet.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ibhosts`, `ibswitches`.
2. Hitung jumlahnya (17 HCA termasuk ufm01, 6 switch).

## Verifikasi otomatis

```bash
make curriculum ID=12
```

Pemeriksaan:

- 17 channel adapter
- 6 switch (4 leaf, 2 spine)

## Pertanyaan dan jawaban

<details><summary>Mengapa ada 4 HCA per server?</summary>

Rail-optimized: tiap GPU/HCA terhubung ke leaf rail yang berbeda.
</details>
