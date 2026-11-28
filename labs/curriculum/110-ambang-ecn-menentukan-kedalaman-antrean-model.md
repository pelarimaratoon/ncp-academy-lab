# UC-110: Ambang ECN menentukan kedalaman antrean (model)

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (RoCE/DCQCN), tuning |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 0.3 s) |

## Tujuan

Membuktikan Kmax rendah menjaga antrean pendek pada DCQCN. Ini MODEL deterministik (laptop tidak punya NIC RoCE/DCB); hasilnya menunjukkan perilaku, bukan angka hardware.

## Prasyarat

- tidak perlu lab (model Python kecil)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `dcqcn-sim --kmin 5 --kmax 15` dan `dcqcn-sim --kmin 60 --kmax 200`.
2. Bandingkan qmax: ambang rendah menghasilkan antrean maksimum jauh lebih kecil.
3. Utilisasi tetap tinggi pada keduanya.

## Verifikasi otomatis

```bash
make curriculum ID=110
```

Pemeriksaan:

- ambang rendah: antrean maksimum lebih kecil

## Pertanyaan dan jawaban

<details><summary>Mengapa antrean pendek penting untuk AI?</summary>

Latensi ekor memperlambat setiap iterasi collective; satu link lambat menahan seluruh job.
</details>
