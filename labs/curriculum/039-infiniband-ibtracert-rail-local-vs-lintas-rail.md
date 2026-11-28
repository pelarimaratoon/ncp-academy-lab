# UC-039: InfiniBand: ibtracert, rail-local vs lintas-rail

| | |
|---|---|
| Level | 2 - Dasar |
| Area | InfiniBand |
| Sumber materi | Day 2 hands-on P5 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Menelusuri jalur antar-LID dan membedakan jalur satu leaf dengan jalur lewat spine.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ibtracert 5 12` (satu leaf).
2. `ibtracert 5 8` (beda rail, lewat spine).

## Verifikasi otomatis

```bash
make curriculum ID=39
```

Pemeriksaan:

- jalur satu leaf tanpa spine
- jalur lintas-rail lewat spine

## Pertanyaan dan jawaban

<details><summary>Mengapa NCCL menyukai trafik rail-aligned?</summary>

Hop lebih sedikit, latensi rendah, dan tidak membebani spine.
</details>
