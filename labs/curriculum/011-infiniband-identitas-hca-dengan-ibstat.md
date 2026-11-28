# UC-011: InfiniBand: identitas HCA dengan ibstat

| | |
|---|---|
| Level | 1 - Pemula |
| Area | InfiniBand |
| Sumber materi | Day 2 U2 (ibstat), hands-on P1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 0.2 s) |

## Tujuan

Membaca status port HCA: state, LID, SM LID, GUID.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make ib-up`, `make ib-shell`.
2. `ibstat`: perhatikan State, Physical state, Base lid, SM lid.

## Verifikasi otomatis

```bash
make curriculum ID=11
```

Pemeriksaan:

- port Active
- LID 5 dari SM
- SM berada di LID 1 (ufm01)

## Pertanyaan dan jawaban

<details><summary>Siapa yang memberi LID?</summary>

Subnet Manager saat inisialisasi fabric; GUID tetap dari pabrik.
</details>
