# UC-021: VLAN access port dan isolasi

| | |
|---|---|
| Level | 2 - Dasar |
| Area | Layer 2 |
| Sumber materi | Day 3 U5 (VLAN-aware bridge) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 24.3 s) |

## Tujuan

Memisahkan dua host di satu switch dengan VLAN berbeda lalu menyatukannya dengan mengganti VLAN port.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Di leaf1: `nv set bridge domain br_default vlan 10,20`; swp8 access 10, swp9 access 20; apply.
2. host1 192.168.5.1/24 dan host2 192.168.5.2/24: ping gagal (VLAN berbeda).
3. Pindahkan swp9 ke VLAN 10, apply, tunggu STP (~8 detik): ping berhasil.

## Solusi

```bash
# --- leaf1 ---
nv set bridge domain br_default vlan 10,20
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20

# --- host1 (host) ---
ip addr flush dev eth2
ip addr add 192.168.5.1/24 dev eth2
ip link set eth2 mtu 1500 up

# --- host2 (host) ---
ip addr flush dev eth2
ip addr add 192.168.5.2/24 dev eth2
ip link set eth2 mtu 1500 up
```

## Verifikasi otomatis

```bash
make curriculum ID=21
```

Pemeriksaan:

- VLAN berbeda: host1 tidak mencapai host2
- pindahkan swp9 ke VLAN 10
- VLAN sama: host1 mencapai host2

## Pertanyaan dan jawaban

<details><summary>Apa arti access port?</summary>

Port yang membawa satu VLAN tanpa tag (PVID/untagged) ke host.
</details>
