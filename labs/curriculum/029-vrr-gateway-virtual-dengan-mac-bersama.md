# UC-029: VRR: gateway virtual dengan MAC bersama

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2/3 |
| Sumber materi | Day 4 U9 (VRR) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:12, 13.3 s) |

## Tujuan

Memastikan host menerima MAC virtual yang sama untuk gateway anycast.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. `make solve P=04`.
2. Dari host1: `ping 172.16.2.254`, lalu `ip neigh show 172.16.2.254`.
3. MAC harus 00:00:5e:00:01:02.

## Solusi

```bash
# Konfigurasi dasar: labs/p04-vrr/solution/<node>.nv (contoh leaf1). Terapkan: make solve P=04
nv set system hostname leaf1
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv set router vrr enable on
nv set interface vlan2 ip address 172.16.2.252/24
nv set interface vlan2 ip vrr address 172.16.2.254/24
nv set interface vlan2 ip vrr mac-address 00:00:5e:00:01:02
nv set interface vlan2 ip vrr state up
nv set interface vlan3 ip address 172.16.3.252/24
nv set interface vlan3 ip vrr address 172.16.3.254/24
nv set interface vlan3 ip vrr mac-address 00:00:5e:00:01:03
nv set interface vlan3 ip vrr state up
```

## Verifikasi otomatis

```bash
make curriculum ID=29
```

Pemeriksaan:

- MAC gateway = MAC VRR

## Pertanyaan dan jawaban

<details><summary>Mengapa gateway VRR tetap hidup saat satu leaf mati?</summary>

Kedua leaf memegang IP dan MAC virtual yang sama; host tidak melihat perbedaan, selama ia tersambung ke leaf yang hidup.
</details>
