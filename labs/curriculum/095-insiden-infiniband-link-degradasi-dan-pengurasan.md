# UC-095: Insiden InfiniBand: link degradasi dan pengurasan (drain)

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Insiden |
| Sumber materi | Day 2 U3, U4 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 35 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:23, 21.6 s) |

## Tujuan

Menemukan link dengan error tinggi dan mengeluarkannya dari fabric tanpa memutus layanan.

## Prasyarat

- `make ib-up` (simulator InfiniBand berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Suntik error pada uplink leaf01 port 21.
2. Deteksi: `perfquery 2 21` menunjukkan SymbolErrorCounter tinggi.
3. Mitigasi: lepas link (Unlink), sweep SM.
4. Verifikasi: semua tujuan lewat port 22 dan jalur tetap ada.

## Verifikasi otomatis

```bash
make curriculum ID=95
```

Pemeriksaan:

- port 21 error tinggi terdeteksi
- tidak ada tujuan lagi lewat port 21
- trafik tetap mengalir lewat spine02

## Pertanyaan dan jawaban

<details><summary>Mengapa drain lebih baik daripada membiarkan link error?</summary>

Link ber-BER tinggi memicu retransmisi dan stall collective; mengeluarkannya lebih baik daripada throughput bergetar.
</details>
