# UC-018: Kubernetes: node, pod, namespace, job

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Kubernetes |
| Sumber materi | Day 5 U5.2 (Kubernetes Overview) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 15 menit |
| Status uji | belum diuji |

## Tujuan

Mengenal objek dasar Kubernetes dan komponen control plane.

## Langkah

1. Sebut komponen: kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy.
2. Bedakan Pod, Job, Deployment, DaemonSet, Namespace, Service.

## Solusi

```bash
Pod       : satu atau lebih container dengan jaringan/penyimpanan bersama.
Job       : menjalankan pod sampai selesai (cocok untuk training batch).
Deployment: menjaga jumlah replika pod tetap berjalan.
DaemonSet : satu replika pod di setiap node (mis. agen monitoring, driver).
Namespace : lingkungan terisolasi untuk multi-tenant, dapat diberi resource quota.
Service   : jaringan (ClusterIP, NodePort, LoadBalancer).
```

## Pertanyaan dan jawaban

<details><summary>Siapa yang memilih node untuk sebuah pod?</summary>

kube-scheduler, berdasarkan kebutuhan resource (mis. 1 GPU) dan node yang memenuhi syarat.
</details>
