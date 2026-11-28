# UC-003: Orientasi lab: siklus nv set, diff, apply

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 3 U3 (NVUE) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:09, 1.2 s) |

## Tujuan

Menjalankan siklus dasar NVUE: ubah konfigurasi pending, lihat diff, apply, lihat hasilnya di Linux.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make shell N=leaf1`.
2. Ketik `nv set system hostname leaf1` dan `nv set interface swp1-2`.
3. `nv config diff`, lalu `nv config apply`.
4. `ip -br link` (swp1-2 UP) dan `nv config history`.

## Solusi

```bash
nv set system hostname leaf1
nv set interface swp1-2
nv config diff
nv config apply
```

## Verifikasi otomatis

```bash
make curriculum ID=3
```

Pemeriksaan:

- swp1 naik setelah apply
- swp5 yang tidak dikonfigurasi tetap down
- riwayat revisi tercatat

## Pertanyaan dan jawaban

<details><summary>Apa bedanya nv set dan nv config apply?</summary>

`nv set` hanya mengubah konfigurasi pending; `apply` mengaktifkannya ke sistem.
</details>
