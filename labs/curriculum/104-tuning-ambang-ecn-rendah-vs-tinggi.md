# UC-104: Tuning ambang ECN: rendah vs tinggi

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (QoS/RoCE), tuning |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 33.4 s) |

## Tujuan

Membandingkan jumlah marking dengan ambang rendah (Kmin 5 KB, Kmax 15 KB) dan tinggi (150 KB / 400 KB) pada beban yang sama.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Jalankan `python3 validation/compute.py ecn-run --min 5000 --max 15000`.
2. Jalankan lagi dengan `--min 150000 --max 400000`.
3. Bandingkan kolom marked: ambang rendah menandai jauh lebih banyak sehingga antrean (latensi) lebih pendek, dengan risiko throughput turun jika terlalu agresif.

## Solusi

```bash
# --- leaf1 ---
nv set interface swp8-9 bridge domain br_default access 10
nv set interface swp9 qos shaper rate 100
nv set qos congestion-control ecn on
nv set qos congestion-control min-threshold 30000
nv set qos congestion-control max-threshold 90000

# --- host1 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.1/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=1

# --- host2 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.2/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=1
```

## Verifikasi otomatis

```bash
make curriculum ID=104
```

Pemeriksaan:

- ambang rendah menghasilkan >= 5x lebih banyak marking

## Pertanyaan dan jawaban

<details><summary>Bagaimana memilih Kmin dan Kmax di produksi?</summary>

Kmin kira-kira 1 BDP-hop, Kmax beberapa kali Kmin, lalu disetel dengan uji beban nyata; terlalu rendah memangkas throughput, terlalu tinggi menambah latensi dan risiko overflow.
</details>
