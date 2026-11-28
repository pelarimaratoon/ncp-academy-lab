# UC-047: Timer BGP: keepalive dan hold

| | |
|---|---|
| Level | 3 - Menengah |
| Area | BGP |
| Sumber materi | Day 4 U12 (timers) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:13, 0.9 s) |

## Tujuan

Memperpendek timer agar kegagalan terdeteksi lebih cepat.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Atur `timers keepalive 1 hold 3` pada neighbor di leaf1 dan spine3.
2. `show bgp neighbors swp1` menampilkan hold time 3 detik.

## Solusi

```bash
# --- leaf1 ---
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set vrf default router bgp neighbor swp1 timers keepalive 1
nv set vrf default router bgp neighbor swp1 timers hold 3

# --- spine3 ---
nv set interface lo ip address 172.16.100.3/32
nv set interface swp1
nv set router bgp autonomous-system 65100
nv set router bgp router-id 172.16.100.3
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.3/32
nv set vrf default router bgp neighbor swp1 timers keepalive 1
nv set vrf default router bgp neighbor swp1 timers hold 3
```

## Verifikasi otomatis

```bash
make curriculum ID=47
```

Pemeriksaan:

- timer hold 3 detik terpasang

## Pertanyaan dan jawaban

<details><summary>Risiko timer terlalu pendek?</summary>

Flap berlebihan saat CPU sibuk; sebaiknya gunakan BFD untuk deteksi cepat dan biarkan timer BGP sedang.
</details>
