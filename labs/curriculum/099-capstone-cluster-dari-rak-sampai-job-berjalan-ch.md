# UC-099: Capstone cluster: dari rak sampai job berjalan (checklist end-to-end)

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Capstone |
| Sumber materi | Seluruh Day 1-5 |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 60 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menyusun urutan validasi lengkap sebelum cluster diserahkan ke tenant.

## Langkah

1. Urutkan lapisan dari fisik sampai aplikasi.
2. Tulis kriteria lulus untuk tiap lapisan.

## Solusi

```bash
1 Fisik/OOB    : power, kabel (LLDP/PTM cocok rencana), BMC terjangkau di jaringan manajemen.
2 Provisioning : BCM: node ditemukan, kategori dan software image benar, node boot dan tersinkron.
3 Ethernet     : underlay BGP unnumbered + BFD up, ECMP, MTU konsisten, EVPN/VNI per tenant, uji negatif isolasi.
4 InfiniBand   : SM master (UFM HA), LID/LFT lengkap, ibdiagnet bersih (speed/width, counter), partisi per tenant.
5 Storage      : throughput baca/tulis dari semua node; checkpoint uji.
6 GPU          : dcgmi diag, nvidia-smi topo, MIG sesuai rencana, benchmark NIC (ib_write_bw) mendekati line rate dengan NUMA benar.
7 Orkestrasi   : Slurm/K8s; GPU/Network Operator; quota dan namespace tenant.
8 Keamanan     : RBAC, audit, zero trust, control plane terpisah.
9 Aplikasi     : job NCCL all-reduce multi-node memenuhi target bus bandwidth.
```

## Pertanyaan dan jawaban

<details><summary>Urutan mana yang tidak boleh dibalik?</summary>

Fisik dan jaringan harus sehat sebelum menyalahkan aplikasi; benchmark NIC sebelum NCCL; NCCL sebelum job produksi.
</details>
