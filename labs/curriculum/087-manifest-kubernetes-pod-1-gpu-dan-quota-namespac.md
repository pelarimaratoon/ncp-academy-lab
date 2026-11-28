# UC-087: Manifest Kubernetes: Pod 1 GPU dan quota namespace

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Kubernetes |
| Sumber materi | Day 5 U5.2 (namespace quota, GPU) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:19, 1.0 s) |

## Tujuan

Menulis Pod yang meminta 1 GPU dan ResourceQuota namespace, divalidasi kerangkanya otomatis.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Pod: image CUDA, perintah nvidia-smi, `resources.limits.nvidia.com/gpu: 1`.
2. Namespace tenant-a dengan ResourceQuota `requests.nvidia.com/gpu: "4"`.

## Solusi

```bash
apiVersion: v1
kind: Namespace
metadata: {name: tenant-a}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: gpu-quota, namespace: tenant-a}
spec:
  hard: {requests.nvidia.com/gpu: "4"}
---
apiVersion: v1
kind: Pod
metadata: {name: smi, namespace: tenant-a}
spec:
  restartPolicy: Never
  containers:
  - name: smi
    image: nvcr.io/nvidia/cuda:12.4.0-base-ubuntu22.04
    command: ["nvidia-smi"]
    resources:
      limits: {nvidia.com/gpu: 1}
```

## Verifikasi otomatis

```bash
make curriculum ID=87
```

Pemeriksaan:

- manifest Namespace/ResourceQuota/Pod valid

## Pertanyaan dan jawaban

<details><summary>Apa yang membuat pod tidak jalan jika quota habis?</summary>

ResourceQuota menolak pembuatan pod yang melebihi total permintaan GPU namespace; pod ditolak saat admission.
</details>
