# UC-107: PFC: lossless vs lossy (model)

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (PFC), model |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 0.2 s) |

## Tujuan

Menunjukkan bahwa PFC mengubah overflow buffer menjadi pause sehingga tidak ada paket terbuang. Ini MODEL deterministik (laptop tidak punya NIC RoCE/DCB); hasilnya menunjukkan perilaku, bukan angka hardware.

## Prasyarat

- tidak perlu lab (model Python kecil)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Jalankan `python3 validation/compute.py pfc-sim --pfc 0`: incast 150% menghasilkan ribuan drop.
2. Jalankan `--pfc 1`: drop 0 dan ada pause event (XOFF/XON).
3. Ubah ambang XOFF/XON di `pfc_sim()` untuk melihat efeknya.

## Verifikasi otomatis

```bash
make curriculum ID=107
```

Pemeriksaan:

- tanpa PFC: buffer overflow, drop > 0
- dengan PFC: drop 0, ada pause event

## Pertanyaan dan jawaban

<details><summary>Apa risiko PFC?</summary>

Pause menyebar mundur (head-of-line blocking, PFC storm, deadlock); karena itu perlu watchdog dan ECN agar pause jarang terjadi.
</details>
