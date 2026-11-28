# UC-115: algbw dan busbw all-reduce NCCL

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Komputasi terdistribusi |
| Sumber materi | Day 1 U1-U2 (NCCL) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung bandwidth algoritma dan bus untuk all-reduce 8 GPU.

## Langkah

1. algbw = ukuran data / waktu. busbw = algbw x 2(n-1)/n untuk all-reduce.
2. Contoh: n = 8 GPU, 1 GiB, selesai dalam 6 ms.
3. Hitung busbw dalam GB/s (1 GiB = 1,073741824 GB).

## Solusi

Rumus/ekspresi yang diverifikasi: `round(1.073741824/0.006*2*7/8, 1)` = **313.2**

```
algbw = 1,0737 GB / 0,006 s = 178,96 GB/s; busbw = 178,96 x 14/8 = 313,2 GB/s. busbw dibandingkan dengan kecepatan link/NVLink untuk menilai efisiensi.
```

## Verifikasi otomatis

```bash
make curriculum ID=115
```

## Pertanyaan dan jawaban

<details><summary>Mengapa memakai busbw, bukan algbw?</summary>

busbw tidak bergantung jumlah rank sehingga dapat dibandingkan langsung dengan bandwidth hardware.
</details>
