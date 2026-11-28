# UC-014: Storage AI: NFS, parallel file system, object

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Storage |
| Sumber materi | Day 1 U3 (Storage for AI) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 20 menit |
| Status uji | belum diuji |

## Tujuan

Memilih jenis storage yang tepat berdasarkan pola akses training.

## Langkah

1. Catat pola akses: data dibaca berulang dan acak; checkpoint ditulis berkala.
2. Bandingkan NFS, parallel/distributed FS, dan object storage.

## Solusi

```bash
NFS             : paling umum, sederhana, POSIX, fitur enterprise (snapshot, replikasi); performa cukup baik.
Parallel/dist FS: data disebar ke banyak controller, klien khusus, mendukung InfiniBand; terbaik untuk I/O besar/paralel.
Object          : skala TB ke PB mudah, akses REST (S3), tanpa direktori; cocok untuk data lake/arsip.
Storage internal HGX (sekitar 30 TB NVMe) = cache performa, BUKAN penyimpanan jangka panjang.
```

## Pertanyaan dan jawaban

<details><summary>Mengapa read/re-read lebih penting daripada write untuk training?</summary>

Dataset dibaca berulang tiap epoch dengan urutan acak; write (checkpoint) makin penting untuk model besar.
</details>

<details><summary>Kapan metadata menjadi puncak beban?</summary>

Saat aplikasi dimulai dan data pertama dibaca.
</details>
