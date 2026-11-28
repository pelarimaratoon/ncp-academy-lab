# UC-027: Salah konfigurasi: LACP di satu sisi, static di sisi lain

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U6 (mode bond) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:12, 19.6 s) |

## Tujuan

Melihat gejala ketidakcocokan mode bond: mitra LACP tidak pernah terisi.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=04b`.
2. Di leaf2: `nv set interface bond56 bond mode static; nv config apply`.
3. Di leaf1: Partner Mac Address menjadi 00:00:00:00:00:00.

## Solusi

```bash
# Konfigurasi dasar: labs/p04b-bond-lacp/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=04b
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface bond56 bond member swp5-6
nv set interface bond56 bond mode lacp
nv set interface bond56 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
```

## Verifikasi otomatis

```bash
make curriculum ID=27
```

Pemeriksaan:

- leaf1 tidak mendapat mitra LACP

## Pertanyaan dan jawaban

<details><summary>Bagaimana mendiagnosisnya di lapangan?</summary>

Periksa Partner Mac dan Aggregator ID di /proc/net/bonding; LACP aktif satu sisi tanpa balasan menandakan mitra tidak berbicara LACP.
</details>
