# UC-111: Merancang jaringan lossless: ECN, PFC, atau routing adaptif?

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Kongesti & lossless |
| Sumber materi | Day 3, Day 1 U2 |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 30 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Memilih kombinasi mekanisme kongesti yang tepat untuk fabric training AI.

## Langkah

1. Tuliskan tujuan: drop nyaris nol, latensi ekor rendah, tanpa deadlock.
2. Petakan peran ECN, PFC, adaptive routing/packet spraying, dan buffer.
3. Tentukan di mana masing-masing dikonfigurasi (NIC, leaf, spine).

## Solusi

```bash
ECN + DCQCN : kontrol laju sender, menjaga antrean pendek (pilihan utama).
PFC         : jaring pengaman lossless pada prioritas RoCE saja; ambang XOFF di atas ambang ECN agar ECN bereaksi lebih dulu.
Adaptive routing / spraying : meratakan beban antar-uplink (UC-093 menunjukkan polarisasi ECMP) sehingga kongesti lokal berkurang.
Buffer/headroom : hitung per port (UC-105).
Operasional  : PFC watchdog, pantau counter pause/ECN, pisahkan kelas trafik (UC-108).
```

## Pertanyaan dan jawaban

<details><summary>Mengapa ambang ECN harus lebih rendah dari XOFF?</summary>

Agar sender sudah memperlambat sebelum PFC perlu mem-pause; PFC tinggal untuk lonjakan yang tidak sempat dikendalikan ECN.
</details>
