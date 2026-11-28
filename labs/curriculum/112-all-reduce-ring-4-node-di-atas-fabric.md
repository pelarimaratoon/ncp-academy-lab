# UC-112: All-reduce ring 4 node di atas fabric

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Komputasi terdistribusi |
| Sumber materi | Day 1 U1-U2 (collective), lab compute |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:47, 27.1 s) |

## Tujuan

Menjalankan all-reduce ring (reduce-scatter + all-gather) nyata melalui TCP antar host1-host4 di atas fabric BGP, dan memverifikasi hasil jumlahnya benar.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Pastikan fabric BGP unnumbered hidup (`make solve P=05`, tunggu ~25 detik).
2. Jalankan `python3 validation/compute.py allreduce --mb 4`.
3. Setiap rank berisi nilai rank+1; hasil benar bila semua elemen = 1+2+3+4 = 10 (correct=yes).
4. busbw = 2(n-1)/n x ukuran / waktu; mirip metrik nccl-tests.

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
make curriculum ID=112
```

Pemeriksaan:

- all-reduce 4 rank selesai dengan hasil benar

## Pertanyaan dan jawaban

<details><summary>Apa bedanya dengan NCCL?</summary>

Ini ring all-reduce Python di CPU; NCCL memakai GPU, NVLink, dan RDMA. Aliran trafik dan rumus busbw sama sehingga fabric dapat diuji sebelum GPU tersedia.
</details>
