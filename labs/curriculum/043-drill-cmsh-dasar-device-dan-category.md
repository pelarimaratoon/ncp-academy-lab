# UC-043: Drill: cmsh dasar (device dan category)

| | |
|---|---|
| Level | 2 - Dasar |
| Area | BCM |
| Sumber materi | Day 5 U2 dan hands-on P1 |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 20 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Berlatih alur cmsh: lihat, tambah, clone node, commit (tidak dijalankan: tidak ada BCM).

## Langkah

1. Tulis urutan perintah, lalu cocokkan dengan kunci.

## Drill (kunci jawaban)

```bash
cmsh
[bcm]% device
[bcm->device]% list
```
Masuk ke shell manajemen, mode device, daftar node.

```bash
[bcm->device]% add physicalnode node002 10.141.0.2
[bcm->device*[node002*]% commit
```
Menambah node fisik; perubahan baru berlaku setelah commit.

```bash
[bcm->device]% clone node001 node002
```
Menduplikasi konfigurasi node.

```bash
[bcm]% category
[bcm->category]% list
```
Mode kategori: kelompok node berbagi konfigurasi.

## Pertanyaan dan jawaban

<details><summary>Apa arti tanda * pada prompt cmsh?</summary>

Ada perubahan yang belum di-commit.
</details>
