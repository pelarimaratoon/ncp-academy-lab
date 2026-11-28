# UC-091: Desain fabric 1.024 GPU: jumlah server, leaf, spine

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Desain |
| Sumber materi | Day 1 U2 (reference architecture) |
| Jenis | CALC, dihitung dan diverifikasi dengan Python |
| Estimasi | 30 menit |
| Status uji | LULUS (diverifikasi otomatis) (2026-11-28 07:14, 0.0 s) |

## Tujuan

Menghitung kebutuhan compute fabric non-blocking untuk 1.024 GPU dengan switch 64 port.

## Langkah

1. Server HGX = 8 GPU -> jumlah server.
2. Setiap GPU 1 port; leaf 32 port bawah -> jumlah leaf.
3. Non-blocking: leaf 32 uplink; spine 64 port -> jumlah spine.

## Solusi

Rumus/ekspresi yang diverifikasi: `[1024//8, 1024//32, 1024//32*32//64]` = **[128, 32, 16]**

```
server = 1024/8 = 128;  leaf = 1024/32 = 32;  spine = (32 leaf x 32 uplink)/64 port = 16
Total port compute = 1024 + kabel leaf-spine 1024. Catat: desain rail-optimized memecah leaf per rail (8 rail), sehingga 32 leaf = 8 rail x 4 leaf per rail.
```

## Verifikasi otomatis

```bash
make curriculum ID=91
```

## Pertanyaan dan jawaban

<details><summary>Bagaimana jika oversubscription 2:1 diizinkan?</summary>

Leaf 43 bawah : 21 atas; jumlah spine turun sekitar setengah tetapi collective lintas-rail bisa tersendat; hindari untuk training berskala besar.
</details>
