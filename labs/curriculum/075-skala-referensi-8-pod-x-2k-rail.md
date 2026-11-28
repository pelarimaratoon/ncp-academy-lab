# UC-075: Skala referensi: 8 POD x 2K rail

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Desain |
| Sumber materi | Day 1 U2 (16.384 GPU) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung total GPU pada desain scale-out referensi.

## Langkah

1. Satu POD 2K rail = 2048 GPU; skala = 8 POD.

## Solusi

Rumus/ekspresi yang diverifikasi: `8*2048` = **16384**

```
8 x 2048 = 16.384 GPU (sesuai materi: hingga 16k GPU)
```

## Verifikasi otomatis

```bash
make curriculum ID=75
```

## Pertanyaan dan jawaban

<details><summary>Apa itu SU?</summary>

Scalable Unit: blok server dan leaf yang diulang; satu POD terdiri 8 SU.
</details>
