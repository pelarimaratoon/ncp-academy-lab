# UC-089: Drill: job GPU multi-node dengan Slurm

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Slurm |
| Sumber materi | Day 1 outline (Slurm), Day 5 |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menulis skrip sbatch untuk 2 node x 8 GPU (ringkasan umum; tidak dijalankan: tidak ada Slurm).

## Langkah

1. Tentukan node, task per node, dan GPU per node.
2. Kirim dengan sbatch, pantau dengan squeue.

## Drill (kunci jawaban)

```bash
#!/bin/bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=8
#SBATCH --gres=gpu:8
#SBATCH --time=01:00:00
srun python train.py
```
Dua node, satu task per GPU, 8 GPU per node via gres.

```bash
sbatch job.sh
squeue -u $USER
sinfo -N -l
```
Kirim job, lihat antrean, lihat status node.

```bash
scancel <jobid>
```
Membatalkan job.

## Pertanyaan dan jawaban

<details><summary>Mengapa satu task per GPU?</summary>

Setiap rank framework (mis. PyTorch DDP) memegang satu GPU; srun menyebar rank ke seluruh GPU.
</details>
