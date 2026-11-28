# UC-050: BGP numbered neighbor dengan alamat IP

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 U11 (BGP Overview) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:14, 4.0 s) |

## Tujuan

Membentuk sesi eBGP klasik dengan alamat /30 dan membandingkannya dengan unnumbered.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1 swp1 10.1.3.1/30, spine3 swp1 10.1.3.2/30.
2. `neighbor 10.1.3.2 remote-as 65100` (leaf1) dan `neighbor 10.1.3.1 remote-as 65101` (spine3).

## Solusi

```bash
# --- leaf1 ---
nv set interface swp1 ip address 10.1.3.1/30
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor 10.1.3.2 remote-as 65100

# --- spine3 ---
nv set interface swp1 ip address 10.1.3.2/30
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor 10.1.3.1 remote-as 65101
```

## Verifikasi otomatis

```bash
make curriculum ID=50
```

Pemeriksaan:

- peer 10.1.3.2 AS 65100
- sesi Established

## Pertanyaan dan jawaban

<details><summary>Kelebihan unnumbered dibanding numbered?</summary>

Tidak ada alamat link untuk direncanakan, dihabiskan, atau salah ketik; cocok untuk fabric skala besar.
</details>
