# UC-114: All-reduce selamat dari kegagalan uplink

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Komputasi terdistribusi |
| Sumber materi | Day 4 (BGP ECMP), UC1 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:48, 35.4 s) |

## Tujuan

Mematikan satu uplink leaf1 dan memastikan all-reduce tetap selesai dengan hasil benar lewat jalur ECMP lain.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Fabric BGP unnumbered hidup (`make solve P=05`).
2. Jalankan `python3 validation/compute.py allreduce --mb 4 --down leaf1:swp1` (swp1 dimatikan, menunggu 8 detik).
3. BGP mencabut jalur swp1; trafik lewat swp2 dan hasil tetap benar.

## Solusi

```bash
# Konfigurasi dasar: labs/p05-bgp-unnumbered/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=05
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 172.16.18.1/24
nv set interface swp9 ip address 172.16.19.1/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.18.0/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.19.0/24
```

## Verifikasi otomatis

```bash
make curriculum ID=114
```

Pemeriksaan:

- all-reduce selesai benar saat leaf1:swp1 mati

## Pertanyaan dan jawaban

<details><summary>Mengapa job NCCL asli bisa tetap terputus?</summary>

Convergence BGP/timer lebih lambat dari timeout NCCL; karena itu BFD dan timer cepat penting (UC-048).
</details>
