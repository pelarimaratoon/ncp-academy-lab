# UC-049: Redistribute connected

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 U12 (redistribute) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:14, 4.0 s) |

## Tujuan

Mengiklankan semua subnet terhubung tanpa menulis network satu per satu.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1 swp8 10.8.8.1/24.
2. `nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on`.
3. Di spine3: prefix 10.8.8.0/24 dari BGP.

## Solusi

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 10.8.8.1/24
nv set vrf default router bgp address-family ipv4-unicast redistribute connected enable on

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32
```

## Verifikasi otomatis

```bash
make curriculum ID=49
```

Pemeriksaan:

- spine3 mempelajari 10.8.8.0/24

## Pertanyaan dan jawaban

<details><summary>Risiko redistribute connected?</summary>

Semua interface terhubung (termasuk manajemen) ikut bocor ke fabric; di produksi gunakan route-map/filter.
</details>
