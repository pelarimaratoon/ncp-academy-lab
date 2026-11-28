# UC-102: Kongesti tanpa ECN: paket terbuang

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3 (QoS/RoCE), lab ECN |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 25 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 20:45, 16.7 s) |

## Tujuan

Membuat bottleneck 100 Mbit di swp9 leaf1 dan melihat paket dibuang ketika sender tidak mendukung ECN.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Pada leaf1: `nv set interface swp9 qos shaper rate 100` (ekstensi lab nv-lite untuk membuat bottleneck) dan aktifkan RED: `nv set qos congestion-control ecn on` dengan Kmin 30.000 dan Kmax 90.000.
2. Host1 dan host2 satu subnet 10.9.0.0/24 (VLAN 10) dengan `tcp_ecn=0`.
3. Jalankan 4 aliran iperf3 dari host1 ke host2: `python3 validation/compute.py ecn-run --keep`.
4. Lihat `nv show qos` pada leaf1: marked 0, dropped besar.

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
sysctl -w net.ipv4.tcp_ecn=0

# --- host2 (host) ---
ip addr flush dev eth2
ip link set eth2 mtu 1500 up
ip addr add 10.9.0.2/24 dev eth2
sysctl -w net.ipv4.tcp_ecn=0
```

## Verifikasi otomatis

```bash
make curriculum ID=102
```

Pemeriksaan:

- TCP tanpa ECN: RED membuang paket (dropped >= 100), marked 0

## Pertanyaan dan jawaban

<details><summary>Mengapa RED membuang paket di sini?</summary>

Paket tanpa bit ECT tidak boleh ditandai, jadi satu-satunya cara memberi sinyal kongesti adalah membuangnya.
</details>

<details><summary>Apa dampak drop pada RDMA?</summary>

RoCE sangat sensitif terhadap kehilangan paket (go-back-N), sehingga jaringan AI memakai ECN/PFC agar nyaris tanpa drop.
</details>
