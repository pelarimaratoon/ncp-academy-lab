# UC-088: GPU Operator dan Network Operator

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Kubernetes |
| Sumber materi | Day 5 U5.2 (GPU and Network Operator) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 20 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menjelaskan komponen yang dipasang operator agar GPU dan NIC RDMA dapat dipakai pod (ringkasan umum; cocokkan dengan slide).

## Langkah

1. Daftar komponen per operator.
2. Jelaskan apa yang berubah jika node ditambah.

## Solusi

```bash
GPU Operator    : mengotomasi driver NVIDIA, container toolkit, device plugin (resource nvidia.com/gpu), DCGM exporter, feature discovery, MIG manager.
Network Operator: mengotomasi driver MOFED, device plugin RDMA/SR-IOV, CNI sekunder (mis. Multus) agar pod mendapat antarmuka RDMA.
Node baru       : operator memasang komponen pada node berlabel GPU/NIC secara otomatis.
```

## Pertanyaan dan jawaban

<details><summary>Mengapa memakai operator, bukan memasang driver manual?</summary>

Konsistensi versi, upgrade terkoordinasi, dan self-healing lewat pola controller Kubernetes.
</details>
