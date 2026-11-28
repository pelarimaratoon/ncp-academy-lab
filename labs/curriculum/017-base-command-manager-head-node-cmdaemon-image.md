# UC-017: Base Command Manager: head node, CMDaemon, image

| | |
|---|---|
| Level | 1 - Pemula |
| Area | BCM |
| Sumber materi | Day 5 U1 (BCM Overview) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 15 menit |
| Status uji | belum diuji |

## Tujuan

Menjelaskan peran BCM dalam menyediakan dan mengelola cluster.

## Langkah

1. Gambar head node, compute node, CMDaemon, database, cmsh, Base View.
2. Jelaskan alur provisioning node dari software image.

## Solusi

```bash
Head node    : menjalankan CMDaemon utama dan database cluster (nama node, IP, MAC); LDAP pusat.
Compute node : menjalankan CMDaemon ringan; berkomunikasi terenkripsi SSL dengan head node.
Alat admin   : Base View (GUI) dan cmsh (shell manajemen).
Software image: direktori berisi filesystem Linux lengkap = cetak biru isi node; node disinkronkan dengan image saat reboot.
Kategori node: sekelompok node berbagi konfigurasi yang sama.
```

## Pertanyaan dan jawaban

<details><summary>Apa keuntungan software image + kategori?</summary>

Perubahan sekali di image/kategori merambat ke banyak node dan mencegah server drift.
</details>
