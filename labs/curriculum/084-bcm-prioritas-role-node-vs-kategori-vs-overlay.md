# UC-084: BCM: prioritas role node vs kategori vs overlay

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | BCM |
| Sumber materi | Day 5 U2 (Roles, overlay) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menentukan role mana yang berlaku bila ada role dari kategori (250), overlay (500 default), dan node (750).

## Langkah

1. Role di level kategori prioritas tetap 250; level node tetap 750.
2. Overlay memakai 0-1000 kecuali 250 dan 750; default 500.
3. Prioritas tertinggi menang.

## Solusi

Rumus/ekspresi yang diverifikasi: `max(250, 500, 750)` = **750**

```
Role yang ditetapkan langsung pada node (750) mengalahkan overlay default (500) dan role kategori (250).
```

## Verifikasi otomatis

```bash
make curriculum ID=84
```

## Pertanyaan dan jawaban

<details><summary>Bolehkah overlay berprioritas 750?</summary>

Tidak: 250 dan 750 dilarang untuk overlay agar tidak ambigu dengan role kategori dan node.
</details>
