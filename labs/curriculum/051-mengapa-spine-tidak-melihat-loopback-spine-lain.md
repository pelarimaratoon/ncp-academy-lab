# UC-051: Mengapa spine tidak melihat loopback spine lain?

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 lab guide P5 (pertanyaan lanjutan) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:14, 16.3 s) |

## Tujuan

Memahami AS-path loop prevention pada desain spine ber-ASN sama.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=05`.
2. Di spine3: `show ip route 172.16.100.4/32` (tidak ada).
3. Dari leaf1 kedua loopback spine terlihat.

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
make curriculum ID=51
```

Pemeriksaan:

- spine3 tidak punya rute ke loopback spine4
- leaf1 punya rute ke spine4

## Pertanyaan dan jawaban

<details><summary>Bagaimana agar spine saling melihat?</summary>

ASN berbeda per spine atau `allowas-in`; biasanya tidak perlu karena spine hanya transit.
</details>
