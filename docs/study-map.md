# Peta materi: unit kursus ke lab

Outline kursus: 7 sesi x 4 jam (NCP Administration Training). Tabel ini memetakan setiap unit ke tempat Anda bisa mempraktikkannya di repo ini.

| Hari / unit materi | Topik | Di repo |
|---|---|---|
| Day 1 U1-U2 | GPU computing, H100, arsitektur referensi NCP HGX | [architecture.md](architecture.md) (tabel jaringan); konsep saja |
| Day 1 U3 | Storage untuk AI (NFS vs parallel FS, "outer ring") | konsep saja |
| Day 1 U4 | Multi-Instance GPU | catatan di bawah |
| Day 1 | Lab DGX A100 + DDN | tidak dapat dijalankan lokal |
| Day 2 U1-U2 | InfiniBand: stack, GUID/LID/GID, SM, partisi, OFED utilities | `labs/ib-sim` |
| Day 2 U3 | ibdiagnet | tidak tersedia (alat proprietary); `iblinkinfo`/`perfquery` memberi sebagian fungsi |
| Day 2 U4 | UFM | tidak dapat dijalankan lokal |
| Day 2 U5 | Keamanan IB, PKEY | konfigurasi `partitions.conf` di `labs/ib-sim` (penegakan tidak disimulasikan) |
| Day 2 hands-on | ibstat, ibhosts, iblinkinfo, ibtracert, ib_write_bw ... | `labs/ib-sim` (kecuali tool RDMA/ibping) |
| Day 3 U1-U4 | Cumulus overview, setup, NVUE, interface | Practice 01-02 |
| Day 3 U5, U7 | VLAN-aware bridge, STP | Practice 03 |
| Day 3 U6 | Bond / LACP | Practice 04b |
| Day 3 U8 | MLAG | tidak diemulasi; perintah di [nvue-cheatsheet.md](nvue-cheatsheet.md) |
| Day 4 U9 | SVI, VRR, VRF | Practice 04 (SVI, VRR); VRF di Practice 07 |
| Day 4 U10-U13 | FRR, BGP, BGP di data center, BGP unnumbered | Practice 05 |
| Day 4 U14-U15 | VXLAN, EVPN | Practice 06 |
| Day 4 U16-U17 | VXLAN routing, symmetric routing | Practice 07 (butuh kernel dengan VRF) |
| Day 3 (QoS/RoCE) | ECN, PFC, DCQCN | UC-101..111: ECN nyata (`tc red ecn`); PFC dan DCQCN berupa model Python (veth tanpa DCB) |
| Day 1 U1-U2 (collective) | All-reduce, NCCL | UC-112..116: ring all-reduce nyata lewat TCP di fabric; drill nccl-tests (tanpa GPU) |
| Day 5 U1-U4 | Base Command Manager: overview, node dan software image, monitoring, user | catatan di bawah |
| Day 5 U5.2 | Kubernetes | konsep saja |
| Day 5 | Performance training, BCM hands-on | tidak dapat dijalankan lokal |

> Deck GB200 yang Anda lampirkan hampir seluruhnya gambar sehingga teksnya tidak terbaca otomatis; tidak ada lab untuk GB200 di sini.

## Catatan singkat untuk topik tanpa lab

Ringkasan umum untuk membantu mengingat. Cocokkan selalu dengan slide dan dokumentasi NVIDIA resmi.

- **MIG:** membagi satu GPU (H100) menjadi hingga 7 instance terisolasi (memori, SM, cache). Alur umum: aktifkan mode (`nvidia-smi -i 0 -mig 1`), lihat profil (`nvidia-smi mig -lgip`), buat instance (`nvidia-smi mig -cgi <profil> -C`), cek (`nvidia-smi -L`).
- **DCGM:** `dcgmi discovery -l` (daftar GPU), `dcgmi diag -r 1|2|3` (diagnostik berjenjang), `dcgmi dmon` (telemetri).
- **BCM (cmsh):** head node mengelola node lewat *category* (kelompok node) dan *software image* yang di-provision ke node saat boot. Shell: `cmsh`, mode `device`, `category`, `softwareimage`. Monitoring bawaan lewat metrik dan health check.
- **K8s vs Slurm:** Slurm untuk antrean job batch HPC; K8s untuk layanan/MLOps dengan GPU Operator dan Network Operator. Keduanya dapat dikelola BCM.
