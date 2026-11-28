# UC-108: Head-of-line blocking karena PFC (model)

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (PFC), model |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 0.2 s) |

## Tujuan

Memperlihatkan korban (victim) yang berbagi prioritas dengan aggressor ikut terhenti, dan bahwa prioritas terpisah menyelamatkannya. Ini MODEL deterministik (laptop tidak punya NIC RoCE/DCB); hasilnya menunjukkan perilaku, bukan angka hardware.

## Prasyarat

- tidak perlu lab (model Python kecil)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `pfc-sim --pfc 1 --same-prio 1`: victim hanya mendapat sekitar 67%.
2. `pfc-sim --pfc 1 --same-prio 0`: victim 100% karena pause hanya pada prioritas aggressor.
3. Simpulkan: pisahkan kelas trafik (prioritas) dan jangan menjadikan semua trafik lossless.

## Verifikasi otomatis

```bash
make curriculum ID=108
```

Pemeriksaan:

- prioritas sama: victim 50-79%
- prioritas berbeda: victim 100%

## Pertanyaan dan jawaban

<details><summary>Bagaimana PFC storm terjadi?</summary>

NIC/switch macet terus-menerus mengirim pause sehingga pause menjalar ke seluruh fabric; PFC watchdog memutus prioritas yang macet.
</details>
