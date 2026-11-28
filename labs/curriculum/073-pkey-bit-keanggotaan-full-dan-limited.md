# UC-073: PKEY: bit keanggotaan full dan limited

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Keamanan |
| Sumber materi | Day 2 U5 (Partitions/PKEY) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Mengekstrak nomor partisi dan keanggotaan dari nilai PKEY 16-bit.

## Langkah

1. Bit tertinggi (MSB) PKEY: 1 = full member, 0 = limited member.
2. Nomor partisi = 15 bit rendah.
3. PKEY 0x8001: full member partisi 0x0001.

## Solusi

Rumus/ekspresi yang diverifikasi: `0x8001 & 0x7FFF` = **1**

```
Aturan komunikasi: full<->full ya; full<->limited ya; limited<->limited TIDAK.
Contoh: 0xFFFF = default partition (0x7FFF) full; 0x7FFF = limited.
Pemakaian limited: storage target (initiator tidak bicara antar-initiator), jaringan manajemen IPoIB.
```

## Verifikasi otomatis

```bash
make curriculum ID=73
```

## Pertanyaan dan jawaban

<details><summary>SM harus full atau limited?</summary>

Full; anggota lain limited agar hanya bisa bicara ke SM/target, bukan antar-anggota.
</details>

<details><summary>Siapa yang menegakkan PKEY?</summary>

Penerima di link layer (HCA); SM mengisi tabel PKEY port.
</details>
