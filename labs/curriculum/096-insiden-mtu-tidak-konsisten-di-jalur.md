# UC-096: Insiden: MTU tidak konsisten di jalur

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Insiden |
| Sumber materi | Day 5 Performance (MTU) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 35 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 41.2 s) |

## Tujuan

Mendiagnosis kegagalan paket besar akibat satu hop ber-MTU kecil dan memperbaikinya.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Host MTU 9000; leaf1 swp1-2 MTU 1500 (salah).
2. Gejala: ping kecil lolos, `ping -M do -s 8972` gagal.
3. Perbaikan: MTU 9216 di uplink, apply, `ip route flush cache` di host; ping besar lolos.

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

# --- host1 (host) ---
ip link set eth2 mtu 9000

# --- host3 (host) ---
ip link set eth2 mtu 9000
```

## Verifikasi otomatis

```bash
make curriculum ID=96
```

Pemeriksaan:

- ping kecil lolos
- ping jumbo gagal (MTU 1500 di uplink)
- jumbo lolos setelah MTU diperbaiki

## Pertanyaan dan jawaban

<details><summary>Mengapa gejalanya bisa menipu?</summary>

Ping kecil, DNS, SSH tetap jalan; hanya aliran bersegmen besar (RDMA/TCP jumbo) yang gagal sehingga job training terlihat 'hang'.
</details>
