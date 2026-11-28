# UC-103: ECN aktif: marking menggantikan drop

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (QoS/RoCE), lab ECN |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:46, 16.6 s) |

## Tujuan

Mengaktifkan ECN di sender sehingga switch menandai (CE) alih-alih membuang paket pada bottleneck yang sama.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Gunakan konfigurasi UC-102 (bottleneck 100 Mbit + RED ecn).
2. Aktifkan ECN di host: `sysctl -w net.ipv4.tcp_ecn=1` (host1 dan host2).
3. Ulangi `python3 validation/compute.py ecn-run --keep`.
4. `nv show qos`: marked ratusan, dropped hampir nol; throughput tetap ~95 Mbit.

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
make curriculum ID=103
```

Pemeriksaan:

- ECN: marked >= 100, dropped < 100, throughput ~90+ Mbit

## Pertanyaan dan jawaban

<details><summary>Apa yang dilakukan TCP saat menerima ECE?</summary>

Mengurangi cwnd seperti saat loss tetapi tanpa retransmisi; pada RoCE fungsi ini dilakukan DCQCN lewat CNP.
</details>
