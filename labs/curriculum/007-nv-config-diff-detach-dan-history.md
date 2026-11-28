# UC-007: nv config diff, detach, dan history

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 3 U3 (nv config diff/history) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 1.0 s) |

## Tujuan

Membaca diff pending dan membatalkannya tanpa mengubah sistem.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `nv set interface swp3 ip address 10.3.3.1/24`.
2. `nv config diff` (tampil `- set:`).
3. `nv config detach` lalu `nv config diff` (kosong).

## Verifikasi otomatis

```bash
make curriculum ID=7
```

Pemeriksaan:

- diff menampilkan perubahan pending
- detach membuang perubahan pending

## Pertanyaan dan jawaban

<details><summary>Apa yang terjadi pada sistem setelah nv config detach?</summary>

Tidak ada: detach hanya membuang konfigurasi pending yang belum di-apply.
</details>
