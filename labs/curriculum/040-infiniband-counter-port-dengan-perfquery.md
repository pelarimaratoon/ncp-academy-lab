# UC-040: InfiniBand: counter port dengan perfquery

| | |
|---|---|
| Level | 2 - Dasar |
| Area | InfiniBand |
| Sumber materi | Day 2 hands-on P2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 10 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:21, 12.4 s) |

## Tujuan

Membaca counter error dan trafik sebuah port.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `perfquery 2 1`.
2. Perhatikan SymbolErrorCounter, LinkDownedCounter, PortXmitDiscards.

## Verifikasi otomatis

```bash
make curriculum ID=40
```

Pemeriksaan:

- counter trafik tersedia
- tidak ada symbol error pada kondisi sehat

## Pertanyaan dan jawaban

<details><summary>Counter mana yang menandakan kabel buruk?</summary>

SymbolErrorCounter, LinkErrorRecoveryCounter, LinkDownedCounter yang naik terus.
</details>
