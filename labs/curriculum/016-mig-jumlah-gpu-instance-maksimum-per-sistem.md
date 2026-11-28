# UC-016: MIG: jumlah GPU instance maksimum per sistem

| | |
|---|---|
| Level | 1 - Pemula |
| Area | MIG |
| Sumber materi | Day 1 U4 (MIG) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 5 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung batas GPU instance pada sistem 8 GPU.

## Langkah

1. MIG mendukung hingga 7 GPU instance per GPU.
2. 8 GPU x 7 instance.

## Solusi

Rumus/ekspresi yang diverifikasi: `8*7` = **56**

```
8 x 7 = 56 GPU instance (sesuai materi: hingga 56 GI pada DGX A100/H100)
```

## Verifikasi otomatis

```bash
make curriculum ID=16
```

## Pertanyaan dan jawaban

<details><summary>Apa isolasi yang diberikan MIG?</summary>

Setiap GI punya alokasi compute dan memori sendiri sehingga job berbeda tidak saling mengganggu.
</details>
