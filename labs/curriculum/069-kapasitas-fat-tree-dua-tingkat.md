# UC-069: Kapasitas fat tree dua tingkat

| | |
|---|---|
| Level | 3 - Menengah |
| Area | Desain |
| Sumber materi | Day 1 U2 (2K rail pod) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung jumlah endpoint maksimum fat tree non-blocking dua tingkat dari switch 64 port.

## Langkah

1. Leaf: 32 port ke bawah, 32 ke atas.
2. Spine: 64 port; jumlah leaf maksimum = 64.
3. Endpoint = leaf x 32.

## Solusi

Rumus/ekspresi yang diverifikasi: `64*32` = **2048**

```
64 leaf x 32 port bawah = 2048 endpoint (setara satu 2K rail POD per rail)
```

## Verifikasi otomatis

```bash
make curriculum ID=69
```

## Pertanyaan dan jawaban

<details><summary>Bagaimana menambah skala di atas itu?</summary>

Tambah tingkat core (tiga tingkat) atau gunakan banyak POD seperti desain 8 POD x 2K rail.
</details>
