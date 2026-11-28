# UC-071: UFM: arsitektur, fitur, dan HA

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | InfiniBand |
| Sumber materi | Day 2 U4 (UFM) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menjelaskan apa yang dikelola UFM dan bagaimana ketersediaan tingginya.

## Langkah

1. Gambar: UFM server, SM, SHARP aggregation manager, REST API, GUI, fabric.
2. Sebutkan fitur utama dan bentuk deployment.

## Solusi

```bash
Fungsi : mengelola Subnet Manager dan layanan SHARP; discovery otomatis, manajemen perangkat terpusat, provisioning, upgrade software/FW.
Fitur  : validasi fabric dan cluster, telemetri jaringan, monitor trafik/performa/kesehatan, laporan, REST API lengkap, GUI web.
Bentuk : software atau appliance (1U, MLNX-OS); mode manajemen penuh atau monitoring saja.
HA     : minimal dua instance (pasangan appliance) dengan heartbeat/sinkronisasi (VIP, DRBD): satu aktif, satu standby.
```

## Pertanyaan dan jawaban

<details><summary>Mengapa SM sebaiknya dikelola UFM, bukan OpenSM mandiri?</summary>

UFM menambah GUI, telemetri, event, topology compare, dan HA terintegrasi; OpenSM mandiri hanya menyediakan fungsi SM.
</details>

<details><summary>Apa itu SHARP?</summary>

In-network aggregation: switch ikut menghitung reduksi sehingga mempercepat collective; dikelola Aggregation Manager.
</details>
