# UC-070: Menulis dan memvalidasi konfigurasi mig-parted

| | |
|---|---|
| Level | 3 - Menengah |
| Area | MIG |
| Sumber materi | Day 1 U4 (mig-parted config) |
| Jenis | RUN, dijalankan di lab dan diverifikasi otomatis |
| Estimasi | 20 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-27 18:18, 0.8 s) |

## Tujuan

Menyusun config.yaml MIG Partition Editor dan memeriksa kerangkanya otomatis.

## Prasyarat

- `make up` (lab bootcamp berjalan)
- Docker Desktop berjalan; perintah `make` dari folder proyek

## Langkah

1. Buat config dengan label `all-disabled` dan `all-1g.5gb`.
2. Validasi: `mig-configs` -> label -> devices, mig-enabled, mig-devices.

## Solusi

```bash
version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7
```

## Verifikasi otomatis

```bash
make curriculum ID=70
```

Pemeriksaan:

- kerangka YAML mig-parted valid

## Pertanyaan dan jawaban

<details><summary>Perintah menerapkannya?</summary>

`sudo nvidia-mig-parted apply -f config.yaml -c all-1g.5gb`; MIG Manager membuatnya persisten setelah reboot.
</details>
