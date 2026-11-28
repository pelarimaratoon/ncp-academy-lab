# UC-062: Policy routing multi-NIC pada GPU server

| | |
|---|---|
| Level | 3 - Menengah |
| Area | AI fabric |
| Sumber materi | Day 1 U2 (multi-NIC HGX) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:23, 0.1 s) |

## Tujuan

Memahami mengapa server dengan 4 NIC memerlukan `ip rule` per alamat sumber.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ip rule` dan `ip route show table 101` di gpu1.
2. Tanpa rule, balasan bisa keluar dari NIC yang salah.

## Verifikasi otomatis

```bash
make curriculum ID=62
```

Pemeriksaan:

- rule per sumber NIC1
- tabel 101 default via leaf1

## Pertanyaan dan jawaban

<details><summary>Mengapa routing default tunggal bermasalah di multi-NIC?</summary>

Balasan memakai tabel utama sehingga bisa keluar dari NIC lain (asimetris) dan dibuang oleh rp_filter atau salah rail.
</details>
