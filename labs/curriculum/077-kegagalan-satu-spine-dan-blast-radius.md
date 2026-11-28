# UC-077: Kegagalan satu spine dan blast radius

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | AI fabric |
| Sumber materi | UC1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:24, 10.4 s) |

## Tujuan

Mematikan seluruh port spine1 dan memastikan semua rail tetap terhubung lewat spine2.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Di spine1: `ip link set swp1..4 down`.
2. Ping lintas-rail tetap berhasil.
3. Leaf1 kini memiliki satu next hop.

## Verifikasi otomatis

```bash
make curriculum ID=77
```

Pemeriksaan:

- lintas-rail tetap hidup
- next hop via spine1 (swp9) hilang dari tabel kernel

## Pertanyaan dan jawaban

<details><summary>Berapa kapasitas lintas-rail tersisa?</summary>

Setengah (satu dari dua spine); karena itu desain menjaga oversubscription 1:1 saat sehat dan memantau headroom.
</details>
