# UC-031: Link point-to-point /31

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Routing |
| Sumber materi | Day 4 U9/U10 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 2.1 s) |

## Tujuan

Memakai /31 untuk menghemat alamat pada link routed.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1 swp1 10.9.9.0/31 dan spine3 swp1 10.9.9.1/31.
2. Ping antar ujung link.

## Solusi

```bash
# --- leaf1 ---
nv set interface swp1 ip address 10.9.9.0/31

# --- spine3 ---
nv set interface swp1 ip address 10.9.9.1/31
```

## Verifikasi otomatis

```bash
make curriculum ID=31
```

Pemeriksaan:

- ping lewat link /31

## Pertanyaan dan jawaban

<details><summary>Mengapa /31 sah untuk link point-to-point?</summary>

RFC 3021: tidak perlu alamat network/broadcast pada link dua titik, jadi 2 alamat cukup.
</details>
