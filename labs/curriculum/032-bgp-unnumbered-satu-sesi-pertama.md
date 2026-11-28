# UC-032: BGP unnumbered: satu sesi pertama

| | |
|---|---|
| Level | 2 - Dasar |
| Area | BGP |
| Sumber materi | Day 4 U13 (BGP Unnumbered) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 4.0 s) |

## Tujuan

Membentuk sesi eBGP antara leaf1 dan spine3 tanpa alamat IP di link.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. leaf1 ASN 65101, spine3 ASN 65100, neighbor swp1 remote-as external.
2. `vtysh -c 'show bgp summary'`: peer berstatus Established.

## Solusi

```bash
# --- leaf1 ---
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external

# --- spine3 ---
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
```

## Verifikasi otomatis

```bash
make curriculum ID=32
```

Pemeriksaan:

- sesi Established

## Pertanyaan dan jawaban

<details><summary>Dari mana alamat next hop?</summary>

IPv6 link-local tetangga yang dipelajari lewat neighbor discovery (RFC 5549).
</details>
