# Web UI: NCP Lab Studio

```bash
make ui          # lalu buka http://127.0.0.1:8088/ (browser terbuka otomatis)
```
UI berjalan di Mac Anda (Python standar, tanpa instalasi tambahan), hanya mendengarkan `127.0.0.1`, dan setiap permintaan API memerlukan token acak yang dibuat saat server start. Hentikan dengan Ctrl-C.


## Kurikulum di dalam UI (116 use case)

Tombol **📚 Kurikulum** membuka sidebar kiri berisi 116 use case, dikelompokkan per level (warna berbeda), dengan pencarian (tekan `/`), filter level (L1-L6) dan jenis (Dijalankan, Hitung, Teori/Drill), serta titik status uji (hijau = lulus verifikasi otomatis).

Klik sebuah use case: panel kanan membuka tab **Use case** berisi
- tujuan, prasyarat lab, dan sumber unit materi;
- **langkah** bercentang dengan progres (tersimpan di browser Anda);
- **solusi** yang bisa disalin (perintah `nv`), ekspresi hitungan untuk jenis CALC, atau kunci jawaban untuk DRILL;
- daftar pemeriksaan otomatis dan pertanyaan-jawaban (lipat/buka);
- tombol **⚙ Terapkan solusi ke lab** (mengatur lab ke keadaan solusi), **✔ Verifikasi** (menjalankan pemeriksaan otomatis, lalu status di sidebar diperbarui), dan **Tandai selesai** (hitungan progres di sidebar).

Topologi di tengah tetap hidup, jadi Anda bisa melihat link naik, sesi BGP terbentuk, dan alamat host muncul saat menerapkan solusi. Use case jenis DRILL/TEORI tidak punya tombol terapkan atau verifikasi karena tidak dieksekusi di laptop.

## Tampilan
- Header menampilkan statistik langsung: node hidup, sesi BGP Established, dan link yang naik.
- Link hijau beranimasi = naik di kedua ujung, merah putus-putus = ada ujung turun, abu = lab belum jalan. Setiap switch menampilkan lampu port dan ringkasan BGP; host menampilkan alamat IP-nya.
- Tombol ◐ mengganti tema gelap/terang (diingat di browser).

## Yang bisa dilakukan
| Fitur | Cara |
|---|---|
| Lihat topologi hidup | Node hijau = container berjalan; link hijau = port naik di kedua ujung, merah = ada ujung turun, abu = lab belum jalan; label `BGP n/m` = peer Established. Diperbarui tiap 5 detik |
| Pindahkan node | Seret node (posisi tersimpan) |
| Edit topologi | **Edit topologi**: `+ Switch`, `+ Host`, `+ Link` (klik node asal lalu tujuan, nama port bisa diubah), `Hapus pilihan`, **Simpan** |
| Jalankan topologi | **Deploy** (menyimpan, membuat file containerlab `topologies/ui-<nama>.clab.yml`, lalu `containerlab deploy`), **Destroy** |
| Lab baru | **Baru**: dua leaf + dua host sebagai awal; beri subnet manajemen yang berbeda dari lab lain yang sedang hidup |
| Info node | Tab Info: interface, state, alamat, ringkasan BGP |
| Konsol | Tab Konsol: tombol cepat (BGP, rute, EVPN, bridge, LLDP, `nv config diff`) atau ketik perintah apa saja |
| Config NVUE | Tab Config nv: tempel baris `nv set ...`, **Terapkan** (`nvl load` + `nv config apply`) dan lihat diff-nya |
| Praktik | Untuk topologi `ncp-bootcamp`: pilih praktik, **Solve**, **Verify**, **Reset** (sama dengan `make solve/verify/reset`) |
| Bahasa | Tombol **EN/ID** di bilah atas mengganti bahasa UI dan kurikulum (default English, pilihan disimpan di browser). Dokumen English ada di `labs/curriculum/en/` |

Topologi disimpan sebagai JSON di `ui/topologies/` (bisa Anda edit atau commit). File YAML containerlab di `topologies/ui-*.clab.yml` dibuat otomatis; hapus saja bila tidak perlu.

## Batasan
- Konsol menjalankan satu perintah per kali (bukan terminal interaktif): program layar-penuh (`vim`, `vtysh` tanpa `-c`, `top`) tidak cocok; untuk itu pakai `make shell N=leaf1`.
- Switch memakai image `ncp-lab/switch`, host `ncp-lab/host`; belum ada pilihan image lain atau pengaturan MTU/ASN per node di UI (atur lewat tab Config atau konsol).
- Node diberi nama port `swpN` (switch) dan `ethN` (host); port tidak boleh dipakai dua kali.
- Config yang Anda terapkan hilang saat `Destroy` kecuali sudah `nv config save` dan container tidak dihapus.
- Perubahan topologi memerlukan **Deploy** ulang (containerlab `--reconfigure` membuat ulang container).
- Hanya diuji di Docker Desktop (tidak di OrbStack/Colima).
