# UC-045: Throughput teoritis InfiniBand dengan bandwidth factor

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Performa |
| Sumber materi | Day 5 Basic Performance Training |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung bandwidth maksimum port 400G dari overhead header.

## Langkah

1. IB: overhead LRH8 + BTH12 + RETH16 + ICRC4 + VCRC2 = 42 B; MTU 4092.
2. Bandwidth = 400 x MTU / (MTU + overhead).

## Solusi

Rumus/ekspresi yang diverifikasi: `400*4092/(4092+42)` = **395.94**

```
IB: 400 x 4092/4134 = 395.9 Gbps (materi: 396)
IPoIB: 400 x 2044/(2044+66) = 387.5
RoCE: 400 x 1024/(1024+82) = 370.3
TCP: 400 x 1460/(1460+82) = 378.7
```

## Verifikasi otomatis

```bash
make curriculum ID=45
```

## Pertanyaan dan jawaban

<details><summary>Mengapa RoCE lebih rendah dari IB pada MTU berbeda?</summary>

Overhead header lebih besar (82 B vs 42 B) dan MTU 1024 menurunkan rasio payload.
</details>
