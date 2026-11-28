# UC-072: UFM: traffic map, kesehatan, dan topology compare

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | InfiniBand |
| Sumber materi | Day 2 U4 (UFM dashboard) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Membaca dashboard UFM untuk menemukan perangkat bermasalah dan perubahan topologi.

## Langkah

1. Pelajari tier traffic map dan arti bar BW vs CBW.
2. Jelaskan master topology snapshot dan laporan banding.

## Solusi

```bash
Tier 1: trafik yang diinjeksi semua adapter.   Tier 2: edge switch -> core (leaf -> spine).
Tier 3: core -> edge switch (spine -> leaf).    Tier 4: edge switch -> adapter.
Bar hijau = bandwidth (%), merah = congested bandwidth (CBW, %); tampil min/rata-rata/maks.
Topology Compare: snapshot master disimpan sebagai referensi (mis. /opt/ufm/files/periodicTopo/master.topo); laporan harian dan custom membandingkan keadaan baru.
Health: system health logs, SM fabric logs, filter event menurut severity/waktu/kata; threshold dan TTL event dapat diatur.
```

## Pertanyaan dan jawaban

<details><summary>Tier mana yang menunjukkan masalah hot spot di spine?</summary>

Tier 2 dan 3 (leaf ke spine dan sebaliknya); CBW merah tinggi berarti kongesti di sana.
</details>
