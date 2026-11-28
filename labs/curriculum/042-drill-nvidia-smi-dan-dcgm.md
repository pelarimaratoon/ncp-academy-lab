# UC-042: Drill: nvidia-smi dan DCGM

| | |
|---|---|
| Level | 2 - Dasar |
| Area | GPU tools |
| Sumber materi | Day 1 outline (DCGM), Day 1 U4 |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 20 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menghafal perintah diagnosis GPU dasar dan maknanya (tidak dijalankan: tidak ada GPU).

## Langkah

1. Tulis perintah untuk tiap pertanyaan, lalu cocokkan dengan kunci.

## Drill (kunci jawaban)

```bash
nvidia-smi
```
Ringkasan GPU, driver, memori, proses; dan bagian MIG devices bila MIG aktif.

```bash
nvidia-smi -L
```
Daftar GPU dan UUID (serta MIG devices).

```bash
nvidia-smi topo -m
```
Matriks topologi: NVLink (NV#), PIX/PXB/PHB/SYS ke NIC dan CPU affinity.

```bash
dcgmi discovery -l
```
Daftar GPU yang dikenal DCGM.

```bash
dcgmi diag -r 1
```
Diagnostik level 1 (cepat); level 2/3 lebih dalam dan lama.

## Pertanyaan dan jawaban

<details><summary>Kapan memakai dcgmi diag dibanding nvidia-smi?</summary>

nvidia-smi untuk status cepat; dcgmi diag untuk memvalidasi kesehatan (stress, memori, PCIe) sebelum GPU diserahkan ke tenant.
</details>
