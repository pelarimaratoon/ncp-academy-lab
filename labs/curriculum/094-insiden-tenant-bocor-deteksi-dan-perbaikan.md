# UC-094: Insiden: tenant bocor, deteksi dan perbaikan

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Insiden |
| Sumber materi | UC2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 35 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:20, 32.2 s) |

## Tujuan

Mendeteksi port yang salah VLAN lewat audit dan memulihkan isolasi.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Gejala: tenant B melihat host tenant A.
2. Audit: `bridge vlan show dev swp9` di leaf2 menunjukkan VLAN 100 (seharusnya 200).
3. Perbaikan: `nv set interface swp9 bridge domain br_default access 200`, apply.
4. Uji negatif ulang.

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
make curriculum ID=94
```

Pemeriksaan:

- audit menemukan swp9 di VLAN 100 (salah)
- kebocoran terbukti
- isolasi pulih setelah perbaikan

## Pertanyaan dan jawaban

<details><summary>Pelajaran proses?</summary>

Perubahan manual tanpa validasi memicu insiden; tambahkan uji negatif otomatis ke pipeline perubahan.
</details>
