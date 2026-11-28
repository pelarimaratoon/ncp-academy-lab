# UC-109: DCQCN konvergen ke pembagian adil (model)

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (RoCE/DCQCN), model |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 0.1 s) |

## Tujuan

Memodelkan 4 sender RoCE yang memakai ECN/CNP untuk berbagi satu link 100 sampai utilisasi tinggi dan adil. Ini MODEL deterministik (laptop tidak punya NIC RoCE/DCB); hasilnya menunjukkan perilaku, bukan angka hardware.

## Prasyarat

- tidak perlu lab (model Python kecil)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Jalankan `python3 validation/compute.py dcqcn-sim`.
2. Output: util (total laju / kapasitas), fairness (indeks Jain), qmax.
3. Baca fungsi `dcqcn_sim()` untuk melihat cut rate alpha/2 dan recovery.

## Verifikasi otomatis

```bash
make curriculum ID=109
```

Pemeriksaan:

- utilisasi >= 0.9 dan fairness >= 0.9

## Pertanyaan dan jawaban

<details><summary>Apa peran CNP?</summary>

Congestion Notification Packet: receiver mengirimnya ke sender saat menerima paket CE; sender menurunkan laju dengan faktor alpha/2.
</details>
