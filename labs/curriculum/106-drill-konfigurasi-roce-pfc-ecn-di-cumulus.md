# UC-106: Drill konfigurasi RoCE: PFC + ECN di Cumulus

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (QoS/RoCE) |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menghafal alur konfigurasi QoS RoCE di switch NVIDIA Spectrum/Cumulus.

## Langkah

1. Tuliskan perintah mengaktifkan profil RoCE lossless.
2. Tuliskan perintah mengatur ambang ECN per traffic class.
3. Tuliskan perintah memeriksa PFC dan counter pause.
4. Cocokkan dengan kunci jawaban; selalu verifikasi sintaks pada dokumentasi rilis Anda.

## Drill (kunci jawaban)

```bash
nv set qos roce enable on
nv set qos roce mode lossless
nv config apply
```
Mengaktifkan profil RoCE bawaan (PFC pada prioritas 3 dan ECN) dalam mode lossless.

```bash
nv set qos congestion-control default-global traffic-class 3 min-threshold 500000 max-threshold 1500000 ecn enabled
```
Mengatur ambang ECN/RED untuk traffic class RoCE; nama profil dan sintaks dapat berbeda per rilis.

```bash
nv show qos roce
nv show qos pfc
nv show interface swp1 qos pfc
```
Memeriksa status RoCE dan PFC; counter pause (tx/rx) menunjukkan port yang mem-pause.

```bash
nv set qos congestion-control ecn on   # di nv-lite lab ini
```
Di nv-lite perintah ini dirender menjadi `tc qdisc ... red ecn` pada semua swp; PFC dicatat tetapi tidak ditegakkan (veth tidak punya DCB).

## Pertanyaan dan jawaban

<details><summary>Mengapa RoCE memakai PFC dan ECN bersamaan?</summary>

ECN menjaga antrean pendek dengan menurunkan laju sender (DCQCN); PFC adalah jaring pengaman lossless agar tidak ada drop saat burst.
</details>
