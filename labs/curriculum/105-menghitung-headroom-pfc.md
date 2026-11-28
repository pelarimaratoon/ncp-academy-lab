# UC-105: Menghitung headroom PFC

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 1 U2, Day 3 (PFC) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung buffer headroom minimum per port per prioritas agar PFC tidak kehilangan paket.

## Langkah

1. Headroom = 2 x MTU (paket yang sedang dikirim di kedua sisi) + data in-flight selama round trip kabel + data selama waktu reaksi pause.
2. Parameter: 400 Gbps, MTU 4096 B, kabel 100 m (5 ns/m, satu arah), waktu reaksi 1 us.
3. In-flight round trip = 2 x 500 ns x 50 GB/s = 50.000 B; reaksi = 1 us x 50 GB/s = 50.000 B.

## Solusi

Rumus/ekspresi yang diverifikasi: `2*4096 + 2*100*5e-9*(400e9/8) + 1e-6*(400e9/8)` = **108192**

```
headroom = 8.192 + 50.000 + 50.000 = 108.192 byte per port per prioritas lossless. Dengan 64 port x 2 prioritas lebih dari 13 MB hanya untuk headroom.
```

## Verifikasi otomatis

```bash
make curriculum ID=105
```

## Pertanyaan dan jawaban

<details><summary>Mengapa kabel lebih panjang butuh headroom lebih besar?</summary>

Lebih banyak data masih dalam perjalanan setelah frame pause dikirim; headroom harus menampungnya agar tidak ada drop.
</details>

<details><summary>Apa akibat headroom kurang?</summary>

Drop di jaringan lossless, yang merusak asumsi RoCE dan memicu retransmisi besar.
</details>
