# UC-093: Insiden: fabric lambat karena polarisasi ECMP

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Insiden |
| Sumber materi | UC3 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 35 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:19, 33.2 s) |

## Tujuan

Mendiagnosis dan memperbaiki distribusi trafik yang menumpuk di satu uplink.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Gejala: throughput antar-server jauh di bawah kapasitas dan satu uplink jenuh.
2. Ukur distribusi: `python3 validation/usecases.py uc3-measure`.
3. Akar masalah: hash policy 0 (L3). Perbaikan: `sysctl -w net.ipv4.fib_multipath_hash_policy=1`.
4. Ukur ulang.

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
make curriculum ID=93
```

Pemeriksaan:

- insiden direproduksi: satu uplink >= 90%
- setelah perbaikan terdistribusi seimbang

## Pertanyaan dan jawaban

<details><summary>Mengapa hash L3 buruk untuk AI?</summary>

Beberapa pasangan IP besar menghasilkan sedikit aliran besar; tanpa port dalam hash mereka bertumpuk pada jalur yang sama.
</details>
