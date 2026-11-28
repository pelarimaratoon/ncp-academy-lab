# UC-046: BGP peer-group

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 U12 (peer-group) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 1.0 s) |

## Tujuan

Menyatukan konfigurasi neighbor yang sama dalam satu peer-group (skala ke banyak spine).

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Di leaf1 buat `peer-group SPINE remote-as external`.
2. Pasangkan swp1 dan swp2 ke grup: `neighbor swp1 peer-group SPINE`.
3. Cek sesi dan `show running-config | include peer-group`.

## Solusi

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp peer-group SPINE remote-as external
nv set vrf default router bgp neighbor swp1 peer-group SPINE
nv set vrf default router bgp neighbor swp2 peer-group SPINE

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32

# --- spine4 ---
nv set interface lo ip address 172.16.100.4/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.4
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.4/32
```

## Verifikasi otomatis

```bash
make curriculum ID=46
```

Pemeriksaan:

- dua sesi Established via peer-group
- konfigurasi memakai peer-group

## Pertanyaan dan jawaban

<details><summary>Apa keuntungan peer-group?</summary>

Satu tempat mengubah kebijakan/timer untuk semua neighbor sejenis; mengurangi kesalahan konfigurasi dan beban update.
</details>
