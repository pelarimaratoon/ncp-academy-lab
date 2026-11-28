# UC-009: Kondisi pabrik: nv config apply empty

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 4 lab guide Practice 1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 1.0 s) |

## Tujuan

Mengembalikan switch ke konfigurasi kosong sebelum memulai lab baru.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Aktifkan swp1: `nv set interface swp1; nv config apply`.
2. `nvl reset` (setara `nv config apply empty`).
3. Pastikan swp1 kembali DOWN.

## Verifikasi otomatis

```bash
make curriculum ID=9
```

Pemeriksaan:

- setelah reset swp1 kembali admin-down

## Pertanyaan dan jawaban

<details><summary>Mengapa penting mulai dari konfigurasi kosong?</summary>

Sisa konfigurasi lama sering menjadi sumber hasil lab yang tidak bisa direproduksi.
</details>
