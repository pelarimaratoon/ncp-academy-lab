# UC-038: InfiniBand: Linear Forwarding Table

| | |
|---|---|
| Level | 2 - Dasar |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 (LFT) dan hands-on P4 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Membaca tabel forwarding switch: tujuan LID ke port keluar.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ibroute 2` (leaf01).
2. Hitung tujuan per port keluar.

## Verifikasi otomatis

```bash
make curriculum ID=38
```

Pemeriksaan:

- LFT berisi sekitar 24 tujuan
- tujuan HCA tercantum

## Pertanyaan dan jawaban

<details><summary>Siapa yang menghitung dan memprogram LFT?</summary>

Subnet Manager lewat routing engine (mis. ftree, updn).
</details>
