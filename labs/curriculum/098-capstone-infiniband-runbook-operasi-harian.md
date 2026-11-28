# UC-098: Capstone InfiniBand: runbook operasi harian

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Capstone |
| Sumber materi | Day 2 seluruh |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 60 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:23, 29.0 s) |

## Tujuan

Menjalankan pemeriksaan harian fabric (SM, inventaris, link, jalur, counter) dan skenario kegagalan sampai pulih.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Pemeriksaan harian: sminfo, ibswitches/ibhosts, iblinkinfo, perfquery.
2. Skenario: putus link, deteksi, pemulihan (UC4).
3. Jalankan `make verify P=ib` dan `make verify P=uc4`.

## Verifikasi otomatis

```bash
make curriculum ID=98
```

Pemeriksaan:

- pemeriksaan harian fabric lulus
- skenario kegagalan dan pemulihan lulus

## Pertanyaan dan jawaban

<details><summary>Apa yang harus ada di runbook nyata tetapi tidak bisa disimulasikan di sini?</summary>

ibdiagnet terjadwal, firmware check, BER test, UFM health/topology compare, dan penanganan fisik kabel.
</details>
