# UC-063: Polarisasi ECMP pada elephant flow

| | |
|---|---|
| Level | 3 - Menengah |
| Area | AI fabric |
| Sumber materi | Day 1 U2 (ECMP), lab AI |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:18, 45.4 s) |

## Tujuan

Mengukur distribusi 16 aliran antar dua server dengan hash L3 vs L4.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. `python3 validation/usecases.py uc3-ecmp`.
3. Hash L3: satu uplink membawa hampir 100%; hash L4: aliran terbagi.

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
make curriculum ID=63
```

Pemeriksaan:

- hash L3 terpolarisasi
- hash L4 terdistribusi

## Pertanyaan dan jawaban

<details><summary>Bagaimana vendor mengatasi polarisasi?</summary>

Flowlet/dynamic load balancing, adaptive routing, atau packet spraying di silikon.
</details>
