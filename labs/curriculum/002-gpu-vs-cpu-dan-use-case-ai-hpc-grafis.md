# UC-002: GPU vs CPU dan use case AI, HPC, grafis

| | |
|---|---|
| Level | 1 - Pemula |
| Area | Fondasi GPU |
| Sumber materi | Day 1 U1 (Intro to GPU Computing) |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 15 menit |
| Status uji | belum diuji |

## Tujuan

Menjelaskan mengapa AI/HPC dijalankan di GPU dan mengapa jaringan menjadi bagian dari performa komputasi.

## Langkah

1. Bandingkan CPU (sedikit core kompleks) dengan GPU (ribuan core sederhana) untuk operasi matriks.
2. Sebutkan tiga kelompok use case: grafis, AI, HPC.
3. Jelaskan mengapa satu node tidak cukup untuk model besar.

## Solusi

```bash
CPU: instruksi kompleks, sedikit core. GPU: instruksi sederhana, jumlah core jauh lebih banyak, memproses data secara paralel.
AI/HPC: beban terlalu besar untuk satu node -> disebar ke banyak node -> komunikasi antar-GPU (collective) menjadi bottleneck -> jaringan sangat menentukan.
```

## Pertanyaan dan jawaban

<details><summary>Mengapa jaringan antar-node memengaruhi waktu training?</summary>

Setiap iterasi GPU saling bertukar gradien (all-reduce). Jika jaringan lambat atau tersendat, GPU menunggu dan utilisasinya turun.
</details>
