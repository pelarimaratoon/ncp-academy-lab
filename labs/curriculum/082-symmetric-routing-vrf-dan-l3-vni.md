# UC-082: Symmetric routing: VRF dan L3 VNI

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | EVPN |
| Sumber materi | Day 4 U16-U17 |
| Jenis | RUN-VRF, butuh kernel dengan VRF (OrbStack/Colima) |
| Estimasi | 40 menit |
| Status uji | dilewati: butuh kernel dengan VRF (bukan Docker Desktop) |

## Tujuan

Routing antar-subnet terdistribusi dengan anycast gateway dan VNI transit per tenant.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=07` (butuh kernel dengan VRF).
2. host1 -> host4 lewat dua gateway VRR.
3. `show evpn vni`: VNI 4001 tipe L3.

## Solusi

```bash
# Konfigurasi dasar: labs/p07-symmetric-routing/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=07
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
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set router vrr enable on
nv set interface vlan10 ip address 172.16.10.252/24
nv set interface vlan10 ip vrr address 172.16.10.254/24
nv set interface vlan10 ip vrr mac-address 00:00:00:00:00:0A
nv set interface vlan10 ip vrr state up
nv set interface vlan10 ip vrf NVIDIA
nv set vrf NVIDIA evpn vni 4001

# --- host4 (host) ---
ping -c 1 -W 2 172.16.20.254 >/dev/null 2>&1
true

# --- host1 (host) ---
ping -c 1 -W 2 172.16.10.254 >/dev/null 2>&1
true
```

## Verifikasi otomatis

```bash
make curriculum ID=82
```

Pemeriksaan:

- L3 VNI 4001
- routing simetris host1 -> host4

## Pertanyaan dan jawaban

<details><summary>Apa beda simetris dan asimetris?</summary>

Simetris: ingress dan egress sama-sama routing lewat L3 VNI sehingga leaf tak perlu semua subnet; asimetris: hanya ingress yang routing.
</details>
