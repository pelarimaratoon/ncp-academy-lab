# UC-080: Kebocoran tenant akibat salah konfigurasi port

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Multi-tenant |
| Sumber materi | UC2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:18, 27.6 s) |

## Tujuan

Menunjukkan bahwa satu port salah VLAN menembus isolasi tenant.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Mulai dari UC2 (`make uc UC=2 A=up`).
2. Di leaf2 pindahkan swp9 (tenant B) ke VLAN 100 (tenant A).
3. host1 kini dapat mencapai host4.

## Solusi

```bash
# Konfigurasi dasar: labs/uc2-tenancy/solution/<node>.nv (contoh leaf1). Terapkan: make uc UC=2 A=up
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set interface swp8 bridge domain br_default access 100
nv set interface swp9 bridge domain br_default access 200
nv set bridge domain br_default vlan 100,200
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 100 vni 5100
nv set bridge domain br_default vlan 200 vni 5200
```

## Verifikasi otomatis

```bash
make curriculum ID=80
```

Pemeriksaan:

- isolasi tenant bocor

## Pertanyaan dan jawaban

<details><summary>Bagaimana mencegahnya?</summary>

Sumber kebenaran tunggal (IaC), validasi otomatis pasca-perubahan, dan audit konfigurasi port vs inventori tenant.
</details>
