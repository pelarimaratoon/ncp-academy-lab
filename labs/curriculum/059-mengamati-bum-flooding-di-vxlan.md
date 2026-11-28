# UC-059: Mengamati BUM flooding di VXLAN

| | |
|---|---|
| Level | 3 - Menengah |
| Area | VXLAN |
| Sumber materi | Day 4 U14 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:17, 24.5 s) |

## Tujuan

Menangkap trafik UDP 4789 dan memahami encapsulation.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06`.
2. Di leaf1: `tcpdump -ni any udp port 4789` sambil ping host1-host3.
3. Lihat paket VXLAN dengan VNI 10.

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
```

## Verifikasi otomatis

```bash
make curriculum ID=59
```

Pemeriksaan:

- paket VXLAN terlihat di underlay

## Pertanyaan dan jawaban

<details><summary>Port UDP VXLAN?</summary>

4789 (IANA).
</details>
