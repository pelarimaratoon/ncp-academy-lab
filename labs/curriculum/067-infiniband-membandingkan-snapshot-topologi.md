# UC-067: InfiniBand: membandingkan snapshot topologi

| | |
|---|---|
| Level | 3 - Menengah |
| Area | InfiniBand |
| Sumber materi | Day 2 U4 (UFM topology compare) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:22, 20.4 s) |

## Tujuan

Meniru topology compare: snapshot sebelum dan sesudah link putus lalu diff.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ibnetdiscover > a.topo`.
2. Putus link (ibsim Unlink), sweep SM.
3. `ibnetdiscover > b.topo` lalu `diff a.topo b.topo`.

## Verifikasi otomatis

```bash
make curriculum ID=67
```

Pemeriksaan:

- diff topologi menunjukkan perubahan

## Pertanyaan dan jawaban

<details><summary>Fitur UFM yang setara?</summary>

Topology Compare: master topology disimpan sebagai referensi lalu dibandingkan harian atau sesuai kebutuhan.
</details>
