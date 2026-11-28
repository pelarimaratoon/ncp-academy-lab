# UC-086: Drill: user LDAP internal dan eksternal

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | BCM |
| Sumber materi | Day 5 U4 (User management) |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 25 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Mengelola pengguna di BCM dan memahami integrasi LDAP eksternal (tidak dijalankan).

## Langkah

1. Tulis perintah membuat dan menghapus user di cmsh.
2. Daftar syarat integrasi LDAP eksternal.

## Drill (kunci jawaban)

```bash
[root@bcm10 ~]# cmsh
[bcm10]% user
[bcm10->user]% add testuser
[bcm10->user*[testuser*]]% commit
```
Membuat user; password wajib agar bisa login.

```bash
[bcm10->user]% remove -d testuser; commit
```
Menghapus user (opsi -d).

```bash
# LDAP eksternal
```
Port 636 di ShoreWall head node harus terbuka; head node dan node eksternal harus saling resolve; health check ldap diubah (user permanen) atau dimatikan; klien LDAP langsung ke server eksternal untuk cluster kecil, replikasi (provider -> consumer) untuk cluster besar; port 389/689 terbuka.

## Pertanyaan dan jawaban

<details><summary>Mengapa replikasi LDAP untuk cluster besar?</summary>

Mengurangi trafik ke server eksternal dan menjaga login tetap jalan saat server eksternal sulit dijangkau.
</details>
