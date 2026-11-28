# UC-101: Probabilitas marking ECN (RED)

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (QoS/RoCE), Day 1 U2 |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung probabilitas switch menandai paket CE pada antrean tertentu.

## Langkah

1. RED memarkir paket secara linear antara Kmin dan Kmax: p = Pmax x (q - Kmin) / (Kmax - Kmin).
2. Hitung untuk Kmin=30.000 B, Kmax=90.000 B, Pmax=0,02 dan antrean 60.000 B.
3. Di bawah Kmin tidak ada marking; di atas Kmax semua paket ditandai.

## Solusi

Rumus/ekspresi yang diverifikasi: `0.02*(60000-30000)/(90000-30000)` = **0.01**

```
p = 0,02 x 30.000 / 60.000 = 0,01 (1%). Di antrean 90.000 B atau lebih marking menjadi 100% pada implementasi ECN switch umum.
```

## Verifikasi otomatis

```bash
make curriculum ID=101
```

## Pertanyaan dan jawaban

<details><summary>Mengapa marking dimulai sebelum buffer penuh?</summary>

Agar sender mengurangi laju sebelum paket terbuang; ECN memberi sinyal kongesti tanpa membuang paket.
</details>
