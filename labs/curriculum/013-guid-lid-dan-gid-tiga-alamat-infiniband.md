# UC-013: GUID, LID, dan GID: tiga alamat InfiniBand

| | |
|---|---|
| Level | 1 - Pemula |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 (GUID, LID, GID) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Membedakan alamat L2 (LID 16-bit), identitas pabrik (GUID 64-bit), dan alamat L3 (GID 128-bit).

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ibstat`: catat Node GUID dan Base lid.
2. GID default = subnet prefix (fe80::) + Port GUID.

## Verifikasi otomatis

```bash
make curriculum ID=13
```

Pemeriksaan:

- Node GUID 64-bit
- Port GUID 64-bit

## Pertanyaan dan jawaban

<details><summary>GID default terbentuk dari apa?</summary>

Subnet prefix 64-bit (default fe80::) digabung Port GUID 64-bit; berbentuk seperti alamat IPv6.
</details>

<details><summary>Siapa yang mengubah LID dan siapa GUID?</summary>

LID ditetapkan SM dan dapat berubah; GUID dibakar vendor dan persisten.
</details>
