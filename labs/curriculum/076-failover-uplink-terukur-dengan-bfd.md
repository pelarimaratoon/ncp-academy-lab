# UC-076: Failover uplink terukur dengan BFD

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | AI fabric |
| Sumber materi | Day 4 U12 (BFD), UC1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:24, 20.8 s) |

## Tujuan

Memutus uplink aktif saat trafik berjalan dan mengukur outage.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `python3 validation/usecases.py uc1-failover`.
2. Hasil: outage dalam ratusan ms.

## Verifikasi otomatis

```bash
make curriculum ID=76
```

Pemeriksaan:

- outage <= 2 detik (BFD)

## Pertanyaan dan jawaban

<details><summary>Bagaimana memperpendek lagi?</summary>

Timer BFD lebih agresif (mis. 100 ms x 3) dan ECMP lokal cepat (prefix-independent convergence).
</details>
