# Practice 01: First steps dengan `nv`

**Materi:** Day 3 Unit 2-4, lab guide Practice 1. **Tujuan:** memakai `nv set / unset / config diff / apply / save / history / patch`, dan memahami bahwa port yang belum dikonfigurasi itu admin-down.

## Persiapan
```bash
make up && make reset
make shell N=leaf1          # prompt: cumulus@leaf1:mgmt:~#
```

## Tugas
1. Lihat kondisi pabrik: `ip -br link` (semua `swp` berstatus DOWN) dan `nv config show`.
2. Atur nama dan aktifkan port yang dipakai:
   ```
   nv set system hostname leaf1
   nv set interface swp1,swp2,swp5,swp6,swp8,swp9
   nv config diff          # perubahan tertunda (pending), belum aktif
   nv config apply         # -> applied [rev_id: N]
   ```
   Jawaban `diff` yang diharapkan: `interface: swp1-2,5-6,8-9: type: swp`.
3. Cek: `ip -br link`, `lldpctl | head -20` (tetangga LLDP), `nv config history`.
4. Hapus link antar-leaf: `nv unset interface swp5-6`, lalu `nv config diff` dan `nv config apply`.
5. Simpan: `nv config save`. Coba `nv config diff applied` dan `nv config diff empty applied`.
6. Patch YAML: buat `patch.yaml` berisi `- set: {interface: {swp1-2: {type: swp}}}` lalu `nv config patch patch.yaml` dan `nv config diff`.
7. Ulangi untuk leaf2, spine3, spine4 (spine memakai swp1-4).

Cek hasil: `make solve P=01` menerapkan jawaban; `make verify P=01` memeriksa semua port naik.

<details><summary>Pertanyaan</summary>

- *Mengapa `nv set` tidak langsung mengubah jaringan?* Karena hanya mengubah konfigurasi pending; `nv config apply` yang mengubah sistem.
- *Apa beda `nv config save` dan `apply`?* `apply` mengaktifkan sekarang, `save` menjadikannya konfigurasi startup (dipulihkan saat boot).
</details>
