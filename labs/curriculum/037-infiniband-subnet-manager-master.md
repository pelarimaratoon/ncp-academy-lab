# UC-037: InfiniBand: subnet manager master

| | |
|---|---|
| Level | 2 - Dasar |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 dan hands-on P4 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Mengenali SM master, LID, dan state-nya.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `sminfo`.
2. Cocokkan SM LID dengan hasil ibstat.

## Verifikasi otomatis

```bash
make curriculum ID=37
```

Pemeriksaan:

- SM berstatus MASTER
- SM di LID 1

## Pertanyaan dan jawaban

<details><summary>Berapa SM master per subnet?</summary>

Hanya satu; SM lain berstatus standby dan mengambil alih bila master gagal.
</details>
