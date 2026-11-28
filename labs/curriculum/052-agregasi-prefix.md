# UC-052: Agregasi prefix

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 U12 (agregasi) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:14, 16.3 s) |

## Tujuan

Meringkas dua /24 host leaf2 menjadi satu /23 untuk mengurangi tabel rute spine.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. Di leaf2: `nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23`.
3. Di spine3 muncul 172.16.28.0/23.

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

# --- leaf2 ---
nv set vrf default router bgp address-family ipv4-unicast aggregate-route 172.16.28.0/23
```

## Verifikasi otomatis

```bash
make curriculum ID=52
```

Pemeriksaan:

- spine3 menerima agregat /23

## Pertanyaan dan jawaban

<details><summary>Trade-off agregasi?</summary>

Tabel rute lebih kecil, tetapi detail kegagalan prefix spesifik tersembunyi (blackhole bila anggota mati).
</details>
