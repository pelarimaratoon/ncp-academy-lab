# UC-008: nv config patch dan replace dengan YAML

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Cumulus / NVUE |
| Sumber materi | Day 4 lab guide Practice 1 (patch/replace) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 15 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:10, 1.0 s) |

## Tujuan

Mengubah konfigurasi dari berkas YAML, cara umum untuk otomasi.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Buat `patch.yaml`: `- set: {interface: {swp3-4: {type: swp}}}`.
2. `nv config patch patch.yaml` lalu `nv config diff`.
3. Perhatikan kunci rentang `swp3-4`.

## Solusi

```bash
echo '- set: {interface: {swp3-4: {type: swp}}}' > patch.yaml
nv config patch patch.yaml
nv config diff
```

## Verifikasi otomatis

```bash
make curriculum ID=8
```

Pemeriksaan:

- patch YAML menghasilkan diff rentang swp3-4

## Pertanyaan dan jawaban

<details><summary>Mengapa YAML cocok untuk otomasi?</summary>

Konfigurasi menjadi data yang bisa dibangkitkan template dan disimpan di Git, lalu diterapkan idempoten.
</details>
