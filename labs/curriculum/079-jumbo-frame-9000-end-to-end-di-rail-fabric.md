# UC-079: Jumbo frame 9000 end-to-end di rail fabric

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | AI fabric |
| Sumber materi | Day 5 Performance (MTU) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:24, 7.4 s) |

## Tujuan

Membuktikan MTU 9000 konsisten dari server melewati leaf dan spine.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `ip route flush cache` (buang PMTU yang tercache dari uji sebelumnya).
2. `ping -M do -s 8972 -I 10.1.1.1 10.2.2.1`.
3. `-s 8973` gagal di sumber (melebihi MTU 9000).

## Verifikasi otomatis

```bash
make curriculum ID=79
```

Pemeriksaan:

- 9000 byte lolos lintas-rail
- 9001 byte ditolak

## Pertanyaan dan jawaban

<details><summary>Apa itu PMTU cache?</summary>

Kernel menyimpan MTU jalur hasil ICMP 'fragmentation needed' beberapa menit; setelah MTU diperbaiki, `ip route flush cache` memastikan nilai lama tidak tersisa.
</details>

<details><summary>Mengapa MTU harus konsisten end-to-end?</summary>

Satu hop dengan MTU kecil menjatuhkan paket DF atau memaksa PMTUD dan fragmentasi yang merusak performa RDMA/TCP.
</details>
