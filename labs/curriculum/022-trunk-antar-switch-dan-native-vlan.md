# UC-022: Trunk antar-switch dan native VLAN

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U5 (trunk dan native VLAN) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:11, 13.3 s) |

## Tujuan

Membawa dua VLAN melewati satu link trunk antar-leaf.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1 dan leaf2: VLAN 10,20; swp8 access 10, swp9 access 20; swp5 `bridge domain br_default` (trunk).
2. host1 dan host3 VLAN 10 (192.168.10.x); host2 dan host4 VLAN 20 (192.168.20.x).
3. `bridge vlan show dev swp5`: VLAN 10 dan 20 tagged, VLAN 1 untagged.

## Solusi

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp5 bridge domain br_default
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- leaf2 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp5 bridge domain br_default
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 192.168.10.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host3 (host) ---
ip addr flush dev eth2
ip addr add 192.168.10.3/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 192.168.20.2/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host4 (host) ---
ip addr flush dev eth2
ip addr add 192.168.20.4/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Verifikasi otomatis

```bash
make curriculum ID=22
```

Pemeriksaan:

- swp5 membawa VLAN 10 dan 20
- VLAN 10 melewati trunk
- VLAN 20 melewati trunk

## Pertanyaan dan jawaban

<details><summary>Apa itu native VLAN?</summary>

VLAN yang dibawa tanpa tag di trunk (default VLAN 1 di Cumulus).
</details>
