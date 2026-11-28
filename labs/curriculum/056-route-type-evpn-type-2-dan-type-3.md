# UC-056: Route type EVPN: Type-2 dan Type-3

| | |
|---|---|
| Level | 3 - Menengah |
| Area | EVPN |
| Sumber materi | Day 4 U15 (route type) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:16, 24.6 s) |

## Tujuan

Mengenali route MAC/IP (Type-2) dan inclusive multicast (Type-3).

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=06`, ping antar-host.
2. `show bgp l2vpn evpn route type macip` (Type-2).
3. `... type multicast` (Type-3).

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
make curriculum ID=56
```

Pemeriksaan:

- route Type-2 (MAC/IP)
- route Type-3 (flood list)

## Pertanyaan dan jawaban

<details><summary>Fungsi Type-3?</summary>

Mengumumkan VTEP yang berpartisipasi di sebuah VNI sehingga flood BUM hanya dikirim ke VTEP terkait (head-end replication).
</details>
