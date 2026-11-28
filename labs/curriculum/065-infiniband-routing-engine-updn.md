# UC-065: InfiniBand: routing engine updn

| | |
|---|---|
| Level | 3 - Menengah |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 (routing engine) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:21, 12.4 s) |

## Tujuan

Menjalankan OpenSM dengan routing engine Up/Down dan memastikan LFT terprogram.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Mulai ulang simulator: `docker run -d --name ncp-ibsim -e IB_ROUTING=updn ncp-lab/ibsim`.
2. Cek log OpenSM dan `ibroute 2`.

## Verifikasi otomatis

```bash
make curriculum ID=65
```

Pemeriksaan:

- OpenSM berjalan dengan routing engine updn
- SM master
- LFT terprogram

## Pertanyaan dan jawaban

<details><summary>Kapan memilih ftree vs updn?</summary>

ftree untuk fat tree teratur (performa lebih baik); updn serbaguna untuk topologi tak beraturan, bebas deadlock.
</details>
