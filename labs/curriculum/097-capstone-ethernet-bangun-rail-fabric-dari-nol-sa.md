# UC-097: Capstone Ethernet: bangun rail fabric dari nol sampai lulus verifikasi

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Capstone |
| Sumber materi | Seluruh Day 3-4, Day 1 U2 |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 90 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:24, 23.7 s) |

## Tujuan

Membangun underlay rail-optimized sesuai spesifikasi (BGP unnumbered + BFD, 4 rail, 2 spine) dan melewati seluruh pemeriksaan otomatis.

## Prasyarat

- `make uc UC=1 A=up` (fabric rail-optimized berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Baca spesifikasi di `labs/uc1-rail-fabric/README.md` (alamat 10.<rail>.<server>.0/31, ASN spine 65000, leaf 65001-65004).
2. Deploy kerangka: `make uc UC=1 A=up` (solusi disertakan; untuk latihan hapus isi `labs/uc1-rail-fabric/solution/*.nv` lalu tulis sendiri dan `nvl load`).
3. Jalankan `make verify P=uc1`: 11 pemeriksaan termasuk failover terukur.
4. Tambahkan satu server dan satu rail baru lewat UI (`make ui`) dan verifikasi.

## Verifikasi otomatis

```bash
make curriculum ID=97
```

Pemeriksaan:

- 11 pemeriksaan capstone lulus

## Pertanyaan dan jawaban

<details><summary>Apa tanda desain Anda benar-benar siap?</summary>

Semua pemeriksaan otomatis hijau termasuk uji kegagalan (failover) dan uji negatif, bukan hanya ping yang berhasil.
</details>
