# UC-001: Peta cluster NCP HGX: komponen dan jaringan

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Arsitektur NCP |
| Sumber materi | Day 1 U2 (NCP HGX Overview) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 20 menit |
| Status uji | belum diuji |

## Tujuan

Menyebut komponen referensi NCP HGX H100 dan fungsi tiap jaringannya, sebagai peta mental untuk semua use case berikutnya.

## Langkah

1. Gambar di kertas: compute node HGX, leaf, spine, storage, switch manajemen.
2. Beri nama tiap jaringan: E-W compute, N-S tenant/in-band, high-speed storage, outer ring (data lake), out-of-band.
3. Tulis teknologi dan fungsi masing-masing, lalu bandingkan dengan solusi.

## Solusi

```bash
E-W compute fabric : InfiniBand NDR (QM9790), 8 rail, fat tree non-blocking; 8 ConnectX-7 per HGX (1 per GPU)
N-S tenant access  : Ethernet (SN5600), BlueField-3 2x200GbE per HGX; juga membawa storage berperforma tinggi
High-speed storage : storage terkonvergensi dengan tenant access (atau fabric terpisah)
Outer ring storage : data lake / raw data, kebutuhan minimal
Out-of-band mgmt   : 1GbE, memantau dan mengelola semua perangkat DC
Skala referensi    : 2K-rail POD, 8 SU per POD, hingga 16.384 GPU (8 POD x 2K)
```

## Pertanyaan dan jawaban

<details><summary>Mengapa compute fabric dan storage/in-band dipisah?</summary>

Agar performa compute tidak terganggu trafik storage/tenant dan agar isolasi keamanan lebih mudah (arsitektur referensi menyebut storage dan in-band independen untuk performa maksimal).
</details>

<details><summary>Apa peran BlueField-3 di setiap HGX?</summary>

DPU untuk storage/in-band: mengoffload dan mempercepat storage, memungkinkan bare-metal-as-a-service zero-trust dan memisahkan infrastruktur dari beban kerja tenant.
</details>
