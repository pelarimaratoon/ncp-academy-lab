# UC-081: EVPN ARP/ND suppression

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | EVPN |
| Sumber materi | Day 4 U15 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:19, 22.7 s) |

## Tujuan

Mengurangi flooding ARP di overlay dengan suppression pada VTEP.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06` lalu `nv set nve vxlan arp-nd-suppress on` di kedua leaf.
2. `bridge -d link show dev vxlan10`: neigh_suppress on.

## Solusi

```bash
# Konfigurasi dasar: labs/p06-vxlan-evpn/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=06
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on

# --- leaf1 ---
nv set nve vxlan arp-nd-suppress on

# --- leaf2 ---
nv set nve vxlan arp-nd-suppress on
```

## Verifikasi otomatis

```bash
make curriculum ID=81
```

Pemeriksaan:

- neigh_suppress aktif pada vxlan10
- konektivitas tetap normal

## Pertanyaan dan jawaban

<details><summary>Bagaimana suppression bekerja?</summary>

VTEP menjawab ARP dari tabel neighbor hasil EVPN Type-2 sehingga request tidak dibanjirkan ke seluruh VTEP.
</details>
