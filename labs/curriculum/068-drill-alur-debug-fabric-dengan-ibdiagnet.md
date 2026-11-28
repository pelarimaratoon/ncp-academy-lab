# UC-068: Drill: alur debug fabric dengan ibdiagnet

| | |
|---|---|
| Level | 3 - Menengah |
| Area | InfiniBand |
| Sumber materi | Day 2 U3 (ibdiagnet) |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menghafal proses debug dan membaca ringkasan laporan ibdiagnet (alat proprietary, tidak ada di simulator).

## Langkah

1. Tuliskan urutan debug 5 langkah, lalu cocokkan dengan kunci.

## Drill (kunci jawaban)

```bash
ibdiagnet -pc
```
Langkah 1: bersihkan semua counter lalu mulai uji.

```bash
(tunggu 30-60 menit, jalankan trafik MPI di semua node)
```
Langkah 2: beri waktu agar error muncul.

```bash
ibdiagnet -ls 50 -lw 4x -P all=1
```
Langkah 3: periksa error di atas ambang; verifikasi speed/width link.

```bash
(perbaiki: reseat/ganti kabel, port switch, HCA)
```
Langkah 4: perbaiki link bermasalah.

```bash
ulangi dari langkah 1
```
Langkah 5: ulangi sampai fabric bersih.

## Pertanyaan dan jawaban

<details><summary>Apa isi output default?</summary>

ibdiagnet.log, .lst (node/port/link), .fdbs (forwarding table), .sm, .pm (counter), .pkey, .db_csv.
</details>

<details><summary>Arti severity?</summary>

I = informasi, W = peringatan, E = error.
</details>
