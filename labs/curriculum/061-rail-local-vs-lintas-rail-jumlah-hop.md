# UC-061: Rail-local vs lintas-rail: jumlah hop

| | |
|---|---|
| Level | 3 - Menengah |
| Area | AI fabric |
| Sumber materi | Day 1 U2 (8 rails) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:23, 5.2 s) |

## Tujuan

Membuktikan jalur rail-local 1 hop leaf dan lintas-rail 3 hop (leaf-spine-leaf).

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `traceroute -n -s 10.1.1.1 10.1.2.1` dari gpu1.
2. `traceroute -n -s 10.1.1.1 10.2.2.1`.

## Verifikasi otomatis

```bash
make curriculum ID=61
```

Pemeriksaan:

- rail-local: tujuan di hop ke-2 (hanya leaf1 di tengah)
- lintas-rail: tujuan di hop ke-4 (leaf, spine, leaf)

## Pertanyaan dan jawaban

<details><summary>Dampak pada NCCL?</summary>

Trafik rail-aligned memakai jalur terpendek; trafik lintas-rail membebani spine dan menambah latensi.
</details>
