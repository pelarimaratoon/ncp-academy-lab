# UC-015: Ukuran checkpoint dan waktu tulis

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Storage |
| Sumber materi | Day 1 U3 (training workflow) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Memperkirakan ukuran checkpoint model 70 miliar parameter dan waktu menulisnya ke storage 20 GB/s.

## Langkah

1. Asumsi umum: bobot bf16 2 B + master weights fp32 4 B + optimizer Adam (m, v fp32) 8 B = 14 B per parameter.
2. Ukuran = parameter x 14 byte; waktu = ukuran / throughput.

## Solusi

Rumus/ekspresi yang diverifikasi: `70e9*14/1e9` = **980**

```
ukuran = 70e9 x 14 B = 980 GB; waktu pada 20 GB/s = 980/20 = 49 detik
```

## Verifikasi otomatis

```bash
make curriculum ID=15
```

## Pertanyaan dan jawaban

<details><summary>Mengapa checkpoint sering ditulis oleh rank 0 atau dibagi per rank?</summary>

Menulis dari satu rank membebani satu jalur; membagi per rank memanfaatkan bandwidth storage paralel.
</details>
