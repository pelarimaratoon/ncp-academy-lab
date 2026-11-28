# UC-041: MIG: kombinasi profil yang valid

| | |
|---|---|
| Level | 2 - Dasar |
| Area | MIG |
| Sumber materi | Day 1 U4 (MIG profile) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung sisa slice jika membuat 3 instance 2g.10gb pada GPU 7 slice.

## Langkah

1. GPU dibagi 7 slice compute; profil 2g memakai 2 slice.
2. 3 x 2g = 6 slice, sisa 1 slice untuk satu 1g.5gb.

## Solusi

Rumus/ekspresi yang diverifikasi: `7-3*2` = **1**

```
7 - 3x2 = 1 slice tersisa -> tambah 1x 1g.5gb (profil sesuai tabel `nvidia-smi mig -lgip`)
```

## Verifikasi otomatis

```bash
make curriculum ID=41
```

## Pertanyaan dan jawaban

<details><summary>Perintah melihat profil yang tersedia?</summary>

`sudo nvidia-smi mig -lgip`.
</details>
