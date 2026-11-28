# UC-020: Prinsip keamanan: zero trust dan isolasi control plane

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Keamanan |
| Sumber materi | Day 1 U2 (zero trust), Day 2 U5 |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 15 menit |
| Status uji | belum diuji |

## Tujuan

Menyebut prinsip keamanan arsitektur referensi dan mekanisme isolasinya.

## Langkah

1. Daftar tantangan: multi-tenant, permukaan serangan membesar.
2. Pasangkan dengan mekanisme: BF3, partisi IB, VNI, namespace.

## Solusi

```bash
Zero trust        : infrastruktur diisolasi dari beban kerja tenant (BlueField-3, bare-metal-as-a-service).
Control plane      : terpisah dari compute.
Isolasi jaringan   : InfiniBand lewat PKEY (dan M_Key), Ethernet lewat VLAN/VNI/VRF.
Isolasi orkestrasi : namespace Kubernetes dengan quota; RBAC dan audit di BCM.
```

## Pertanyaan dan jawaban

<details><summary>Apa beda PKEY dan M_Key?</summary>

PKEY memisahkan partisi trafik data; M_Key melindungi akses manajemen ke port/node InfiniBand.
</details>
