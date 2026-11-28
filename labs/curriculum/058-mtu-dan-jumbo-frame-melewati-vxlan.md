# UC-058: MTU dan jumbo frame melewati VXLAN

| | |
|---|---|
| Level | 3 - Menengah |
| Area | VXLAN |
| Sumber materi | Day 4 U14 (overhead VXLAN) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:17, 22.7 s) |

## Tujuan

Membuktikan ping jumbo 9000 byte lolos melalui overlay (overhead 50 byte).

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06`; set MTU host 9000.
2. `ping -M do -s 8972 172.16.10.28` dari host1.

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

# --- host1 (host) ---
ip link set eth2 mtu 9000

# --- host3 (host) ---
ip link set eth2 mtu 9000
```

## Verifikasi otomatis

```bash
make curriculum ID=58
```

Pemeriksaan:

- paket 9000 byte lolos lewat VXLAN
- MTU vxlan10 = 9166 (9216 - 50)

## Pertanyaan dan jawaban

<details><summary>Dari mana 9166?</summary>

MTU underlay 9216 dikurangi overhead VXLAN 50 byte (outer IP 20 + UDP 8 + VXLAN 8 + inner Ethernet 14).
</details>
