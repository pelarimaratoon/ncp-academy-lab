# UC-028: SVI dan routing antar-VLAN

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2/3 |
| Sumber materi | Day 4 U9 (SVI) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:12, 12.2 s) |

## Tujuan

Membuat gateway di switch (SVI) agar dua VLAN dapat berkomunikasi.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1: VLAN 2 (swp8) dan VLAN 3 (swp9).
2. `nv set interface vlan2 ip address 172.16.2.1/24` dan vlan3 172.16.3.1/24.
3. host1 172.16.2.11 gateway .1; host2 172.16.3.12 gateway .1; ping lintas VLAN.

## Solusi

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 2-3
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv set interface vlan2 ip address 172.16.2.1/24
nv set interface vlan3 ip address 172.16.3.1/24

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 172.16.2.11/24 dev eth2
ip link set eth2 mtu 1500 up
ip route replace 172.16.0.0/16 via 172.16.2.1 dev eth2

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 172.16.3.12/24 dev eth2
ip link set eth2 mtu 1500 up
ip route replace 172.16.0.0/16 via 172.16.3.1 dev eth2
```

## Verifikasi otomatis

```bash
make curriculum ID=28
```

Pemeriksaan:

- routing antar-VLAN lewat SVI
- SVI vlan2 berisi gateway

## Pertanyaan dan jawaban

<details><summary>Apa bedanya SVI dan port routed?</summary>

SVI adalah interface L3 untuk sebuah VLAN pada bridge; port routed adalah L3 langsung di port fisik.
</details>
