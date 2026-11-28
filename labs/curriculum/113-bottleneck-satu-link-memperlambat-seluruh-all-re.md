# UC-113: Bottleneck satu link memperlambat seluruh all-reduce

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Komputasi terdistribusi |
| Sumber materi | Day 1 U2 (collective), performa |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:47, 29.9 s) |

## Tujuan

Membatasi satu host ke 30 Mbit dan melihat busbw seluruh job turun drastis (straggler).

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Jalankan all-reduce sehat: `python3 validation/compute.py allreduce --mb 4` (ratusan Mbit).
2. Jalankan dengan batas: `--rate 30` membatasi eth2 semua host ke 30 Mbit (tbf).
3. Bandingkan busbw: job berjalan sebesar link paling lambat.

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
make curriculum ID=113
```

Pemeriksaan:

- busbw sehat >= 5x busbw terbatas

## Pertanyaan dan jawaban

<details><summary>Mengapa satu link lambat memengaruhi semua?</summary>

Collective sinkron: setiap langkah menunggu rank paling lambat, sehingga seluruh job bergerak sebesar link terburuk.
</details>
