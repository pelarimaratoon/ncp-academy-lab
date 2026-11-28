# UC-074: Mengonfigurasi partisi tenant di OpenSM

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Keamanan |
| Sumber materi | Day 2 U5 (partitions.conf) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:22, 18.4 s) |

## Tujuan

Menulis partitions.conf untuk dua tenant dan memuatnya ke SM (penegakan PKEY tidak disimulasikan).

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Edit `/etc/opensm/partitions.conf` di kontainer simulator.
2. Format: `<nama>=<pkey>, ipoib : <portguid>=full, ...;`.
3. `pkill -HUP opensm`; pastikan SM tetap MASTER.

## Solusi

```bash
Default=0x7fff, ipoib : ALL=full;
tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;
tenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;
```

## Verifikasi otomatis

```bash
make curriculum ID=74
```

Pemeriksaan:

- dua partisi tenant tertulis
- SM tetap master setelah reload

## Pertanyaan dan jawaban

<details><summary>Apa isi ipoib pada definisi partisi?</summary>

Flag yang membuat SM membuat multicast group IPoIB untuk partisi itu.
</details>

<details><summary>Mengapa tidak bisa diuji di simulator?</summary>

ibsim tidak menegakkan PKEY pada data path dan SA menolak kueri PKey tabel dari requester tak tepercaya.
</details>
