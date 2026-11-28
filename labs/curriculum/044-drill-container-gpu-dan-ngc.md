# UC-044: Drill: container GPU dan NGC

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Container |
| Sumber materi | Day 1 outline (NGC, Docker) |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 15 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Mengenal alur menjalankan container GPU dari registry NGC (tidak dijalankan: tidak ada GPU).

## Langkah

1. Tulis perintah menjalankan container dengan akses semua GPU dan memeriksa GPU di dalamnya.

## Drill (kunci jawaban)

```bash
docker run --rm --gpus all nvcr.io/nvidia/pytorch:<tag> nvidia-smi
```
Menjalankan nvidia-smi di dalam container NGC dengan semua GPU (butuh NVIDIA Container Toolkit).

```bash
docker images
```
Image yang sudah ada di cache lokal; cache mengurangi waktu tarik image pada node.

## Pertanyaan dan jawaban

<details><summary>Mengapa memakai image NGC?</summary>

Image teruji dan dioptimalkan NVIDIA (CUDA, cuDNN, NCCL) sehingga hasil konsisten antar node.
</details>
