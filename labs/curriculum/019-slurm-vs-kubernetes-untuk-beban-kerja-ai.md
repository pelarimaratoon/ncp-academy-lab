# UC-019: Slurm vs Kubernetes untuk beban kerja AI

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Control plane |
| Sumber materi | Day 1 outline (K8s vs Slurm), Day 5 |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 10 menit |
| Status uji | belum diuji |

## Tujuan

Memilih workload manager yang sesuai.

## Langkah

1. Daftar karakter beban: batch multi-node bergantian, layanan inferensi, MLOps.

## Solusi

```bash
Slurm: antrean job batch HPC/training multi-node, penjadwalan berbasis alokasi.
Kubernetes: layanan/MLOps, inferensi, container-native; GPU Operator dan Network Operator.
BCM dapat menyiapkan dan mengelola keduanya.
```

## Pertanyaan dan jawaban

<details><summary>Bisakah satu cluster menjalankan keduanya?</summary>

Bisa, dengan pembagian node atau kebijakan; BCM mendukung konfigurasi Slurm dan Kubernetes (serta auto scaler antar keduanya).
</details>
